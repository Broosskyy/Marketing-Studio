// Entry on Vercel. vercel.json sends every address that is not a static file here.
import { handle } from '../server/app.mjs';

export default { fetch: handle };
