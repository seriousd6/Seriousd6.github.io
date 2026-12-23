// /biblepedia/<slug>/data.json — what the article's page carries inline (#bp-page-data), as a file of its own:
// its index entry, its row of the link graph and its Nave's topics (about 1 KB compressed). An open Biblepedia page
// that moves to another article reads this instead of index.json and links.json (750 KB compressed together).
import { biblepediaPages } from '../../../lib/biblepedia-pages.mjs';

export async function getStaticPaths() {
  return biblepediaPages().map(({ e, pageData }) => ({ params: { slug: e.id }, props: { pageData } }));
}

export async function GET({ props }) {
  return new Response(JSON.stringify(props.pageData), { headers: { 'Content-Type': 'application/json' } });
}
