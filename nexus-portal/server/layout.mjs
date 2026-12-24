import { h } from './html.mjs';
import { asset } from './assets.mjs';
export const icon = () => '';
export const doorPage = (ctx, { title, body }) => h`<!doctype html><html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>${title}</title>${body}</html>`;
