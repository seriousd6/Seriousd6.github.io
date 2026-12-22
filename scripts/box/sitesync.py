#!/usr/bin/env python3
"""Copy only what changed: the helper behind refresh-bible-site.sh's fast copy (B - Mgr, 2026-12-22, at David's request).

A refresh used to send the whole site, about 2.3 GB in 85,000 files, through wsl.exe every time. Most of it had not
changed. This lists what a refresh would send, with a checksum for each file; the box keeps every file it already
has with the same checksum and is sent only the rest.

  On the PC:  python sitesync.py manifest OUT DIST_DIR DATA_PATH...
      Lists every file the full copy sends: DIST_DIR's files at the top of the site, then each DATA_PATH (a file or a
      folder, relative to the current folder) at its own path; a later one replaces an earlier one at the same path,
      as the second tar does. One line a file: sha1, size, source ("dist" or "."), path. Checksums are kept in a
      cache by size and time, so an unchanged data file is not read again.

  On the box: python3 sitesync.py prepare BASE MANIFEST [full]
      Makes BASE/site.new from hard links of BASE/site (no space, a few seconds), then removes from it every file
      the manifest does not list or that differs from it. A changed file is removed, never written over: its inode
      is shared with the live site. Prints the files still to send, one "source<TAB>path" a line. With "full", or
      with no site yet, site.new starts empty and every file is to send.

  On the box: python3 sitesync.py verify BASE MANIFEST
      Checks that site.new holds exactly the manifest's files with the manifest's checksums; exit 1 if not. Files
      sent this time are read again; kept ones are matched by inode, size and time against the checksums kept in
      BASE/site.hashes.json, and read again when those differ. Then writes that file for the next refresh.

The live site's folder is only read here. Nothing is ever written into an existing file.
"""
import hashlib, json, os, shutil, stat, subprocess, sys
from concurrent.futures import ThreadPoolExecutor


def sha1_of(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def files_under(top):
    """Every file under top, as paths relative to it with / between parts. A link or other odd entry stops the run."""
    if os.path.isfile(top):
        return [""]
    out = []
    for root, dirs, names in os.walk(top):
        for d in dirs:
            if os.path.islink(os.path.join(root, d)):
                sys.exit(f"sitesync: {os.path.join(root, d)} is a link; the fast copy does not handle links")
        for n in names:
            p = os.path.join(root, n)
            if not stat.S_ISREG(os.lstat(p).st_mode):
                sys.exit(f"sitesync: {p} is not a plain file; the fast copy does not handle it")
            out.append(os.path.relpath(p, top).replace(os.sep, "/"))
    return out


def check_name(rel):
    if not rel or "\t" in rel or "\n" in rel or "\r" in rel or rel.startswith("/") or ".." in rel.split("/"):
        sys.exit(f"sitesync: cannot handle the file name {rel!r}")


def manifest(out, dist, data_paths):
    cache_file = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "kbs-refresh-hashes.json")
    try:
        with open(cache_file, encoding="utf-8") as f:
            cache = json.load(f)
    except (OSError, ValueError):
        cache = {}
    new_cache, entries, files = {}, {}, []
    sources = [("dist", dist, "")] + [(".", p, p.rstrip("/")) for p in data_paths]
    for src, top, prefix in sources:
        if not os.path.exists(top):
            sys.exit(f"sitesync: {top} is missing")
        for rel in files_under(top):
            path = os.path.join(top, rel) if rel else top
            site_rel = "/".join(x for x in (prefix, rel) if x)
            check_name(site_rel)
            st = os.stat(path)
            files.append((src, path, site_rel, os.path.abspath(path), st.st_size, st.st_mtime_ns))
    # Every build rewrites all 16,600 pages, and the first read of a new file on this PC waits about 30 ms (the
    # antivirus, most likely). The waits overlap: 32 readers at once read them 9 times faster than one (2026-12-22).
    todo = sorted({f[3] for f in files if (cache.get(f[3]) or [None, None])[:2] != [f[4], f[5]]})
    with ThreadPoolExecutor(32) as pool:
        fresh = dict(zip(todo, pool.map(sha1_of, todo)))
    for src, path, site_rel, key, size, mtime in files:
        digest = fresh[key] if key in fresh else cache[key][2]
        new_cache[key] = [size, mtime, digest]
        entries[site_rel] = (digest, size, src)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        for rel in sorted(entries):
            digest, size, src = entries[rel]
            f.write(f"{digest}\t{size}\t{src}\t{rel}\n")
    tmp = cache_file + ".new"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(new_cache, f)
    os.replace(tmp, cache_file)
    print(f"Manifest: {len(entries)} files, {sum(e[1] for e in entries.values()) / 1e6:.0f} MB.", file=sys.stderr)


def read_manifest(path):
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            digest, size, src, rel = line.rstrip("\n").split("\t")
            out[rel] = (digest, int(size), src)
    if not out:
        sys.exit("sitesync: the manifest is empty")
    return out


def load_hashes(base):
    try:
        with open(os.path.join(base, "site.hashes.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_hashes(base, hashes):
    tmp = os.path.join(base, "site.hashes.json.new")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(hashes, f)
    os.replace(tmp, os.path.join(base, "site.hashes.json"))


def known_sha1(hashes, rel, st):
    """The checksum kept for this path if its inode, size and time still match, else None."""
    hit = hashes.get(rel)
    if hit and hit[0] == st.st_ino and hit[1] == st.st_size and hit[2] == st.st_mtime_ns:
        return hit[3]
    return None


def prune_empty(top):
    for root, dirs, names in os.walk(top, topdown=False):
        if root != top and not os.listdir(root):
            os.rmdir(root)


def prepare(base, manifest_path, full):
    want = read_manifest(manifest_path)
    site, new = os.path.join(base, "site"), os.path.join(base, "site.new")
    if os.path.lexists(new):
        shutil.rmtree(new)
    hashes = load_hashes(base)
    kept, removed, have = 0, 0, set()
    if full or not os.path.isdir(site):
        os.mkdir(new)
    else:
        subprocess.run(["cp", "-al", site, new], check=True)
        for root, dirs, names in os.walk(new):
            for n in [d for d in dirs if os.path.islink(os.path.join(root, d))]:
                os.unlink(os.path.join(root, n))  # a link to a folder: removed, never followed
                dirs.remove(n)
                removed += 1
            for n in names:
                p = os.path.join(root, n)
                rel = os.path.relpath(p, new).replace(os.sep, "/")
                entry = want.get(rel)
                st = os.lstat(p)
                if entry and stat.S_ISREG(st.st_mode) and st.st_size == entry[1]:
                    digest = known_sha1(hashes, rel, st) or sha1_of(p)
                    if digest == entry[0]:
                        hashes[rel] = [st.st_ino, st.st_size, st.st_mtime_ns, digest]
                        have.add(rel)
                        kept += 1
                        continue
                os.unlink(p)
                removed += 1
        prune_empty(new)
    save_hashes(base, {rel: hashes[rel] for rel in have})
    need = [rel for rel in want if rel not in have]
    size = sum(want[rel][1] for rel in need)
    for rel in sorted(need):
        print(f"{want[rel][2]}\t{rel}")
    print(f"Fast copy: {kept} files kept, {removed} removed, {len(need)} to send ({size / 1e6:.1f} MB).", file=sys.stderr)


def verify(base, manifest_path):
    want = read_manifest(manifest_path)
    new = os.path.join(base, "site.new")
    hashes = load_hashes(base)
    found = set(files_under(new))
    missing, extra, wrong = sorted(set(want) - found), sorted(found - set(want)), []
    out = {}
    for rel in sorted(found & set(want)):
        p = os.path.join(new, rel)
        st = os.lstat(p)
        digest = known_sha1(hashes, rel, st) or sha1_of(p)
        if digest != want[rel][0] or st.st_size != want[rel][1]:
            wrong.append(rel)
        out[rel] = [st.st_ino, st.st_size, st.st_mtime_ns, digest]
    if missing or extra or wrong:
        for label, items in (("missing", missing), ("not in the manifest", extra), ("different", wrong)):
            if items:
                print(f"sitesync: {len(items)} {label}, such as: {', '.join(items[:5])}", file=sys.stderr)
        sys.exit(1)
    save_hashes(base, out)
    print(f"Checked: site.new holds exactly the {len(want)} files built, each with its checksum.")


def main():
    args = sys.argv[1:]
    if len(args) >= 3 and args[0] == "manifest":
        manifest(args[1], args[2], args[3:])
    elif len(args) in (3, 4) and args[0] == "prepare" and args[3:] in ([], ["full"]):
        prepare(args[1], args[2], args[3:] == ["full"])
    elif len(args) == 3 and args[0] == "verify":
        verify(args[1], args[2])
    else:
        sys.exit(__doc__)


main()
