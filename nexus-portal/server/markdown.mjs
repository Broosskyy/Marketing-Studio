// Markdown -> HTML for reports of this project. Text is always escaped, HTML in the source is shown as text, and an address
// only becomes a link when it starts with http(s), points to a heading, or belongs to a content of the portal.
import { escape, raw } from './html.mjs';

export function slug(text) {
  return text.toLowerCase().replace(/[`*~]/g, '').replace(/[^\p{L}\p{N}\s_-]/gu, '').trim().replace(/\s/g, '-');
}

const plainText = (text) => text
  .replace(/!\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/[*`~]|(?<!\w)_|_(?!\w)/g, '').trim();

// "(address "title")" behind a link text; returns [address, position after the bracket]
function target(text, at) {
  let depth = 0;
  for (let i = at; i < text.length && i < at + 2000; i += 1) {
    if (text[i] === '\\') i += 1;
    else if (text[i] === '(') depth += 1;
    else if (text[i] === ')') {
      depth -= 1;
      if (!depth) {
        const inside = text.slice(at + 1, i).trim().replace(/\s+(?:"[^"]*"|'[^']*')$/, '');
        return [inside.replace(/^<(.*)>$/, '$1'), i + 1];
      }
    }
  }
  return null;
}

function closing(text, at) {
  let depth = 0;
  for (let i = at; i < text.length && i < at + 1000; i += 1) {
    if (text[i] === '\\') i += 1;
    else if (text[i] === '[') depth += 1;
    else if (text[i] === ']' && !(depth -= 1)) return i;
  }
  return -1;
}

const isWord = (c) => c !== undefined && /[\p{L}\p{N}]/u.test(c);

function inline(text, env, depth = 0) {
  let out = '';
  let from = 0;
  // Up to where a closing mark was looked for in vain: nobody has to look there again, that keeps the work linear.
  const vain = {};
  const flush = (to) => { out += escape(text.slice(from, to)); };
  if (depth > 6) return escape(text);
  for (let i = 0; i < text.length;) {
    const c = text[i];
    if (c === '\\' && /[!-/:-@[-`{-~]/.test(text[i + 1] ?? '')) {
      flush(i); out += escape(text[i + 1]); i += 2; from = i; continue;
    }
    if (c === '`') {
      const run = /^`+/.exec(text.slice(i, i + 20))[0];
      const end = vain[run] ? -1 : text.indexOf(run, i + run.length);
      if (end < 0) vain[run] = text.length;
      if (end > 0) {
        flush(i); out += `<code>${escape(text.slice(i + run.length, end).replace(/^ (.*) $/, '$1'))}</code>`;
        i = end + run.length; from = i; continue;
      }
    }
    if (c === '!' && text[i + 1] === '[') {
      const end = closing(text, i + 1);
      const to = end > 0 && text[end + 1] === '(' ? target(text, end + 1) : null;
      if (to) {
        const alt = text.slice(i + 2, end);
        flush(i); out += String(env.image(to[0], alt) ?? `<span class="fehlt">Bild nicht im Portal: ${escape(alt || to[0])}</span>`);
        i = to[1]; from = i; continue;
      }
    }
    if (c === '[') {
      const end = closing(text, i);
      const to = end > 0 && text[end + 1] === '(' ? target(text, end + 1) : null;
      if (to) {
        const label = inline(text.slice(i + 1, end), env, depth + 1);
        const link = address(to[0], env);
        flush(i);
        out += link ? `<a href="${escape(link.href)}"${link.external ? ' target="_blank" rel="noopener noreferrer"' : ''}>${label}</a>`
          : `<span class="fehlt" title="Nicht im Portal">${label}</span>`;
        i = to[1]; from = i; continue;
      }
    }
    if (c === '<' || c === 'h') {
      const bare = /^<?(https?:\/\/[^\s<>"]+)>?/.exec(text.slice(i, i + 2000));
      if (bare && !isWord(text[i - 1]) && (c === 'h' || bare[0].endsWith('>'))) {
        const url = c === 'h' ? bare[1].replace(/[.,;:!?)\]]+$/, '') : bare[1];
        flush(i); out += `<a href="${escape(url)}" target="_blank" rel="noopener noreferrer">${escape(url)}</a>`;
        i += c === 'h' ? url.length : bare[0].length; from = i; continue;
      }
      const br = c === '<' && /^<br\s*\/?>/i.exec(text.slice(i, i + 10));
      if (br) { flush(i); out += '<br>'; i += br[0].length; from = i; continue; }
    }
    if (c === '*' || c === '_' || c === '~') {
      const mark = text.startsWith(c + c, i) ? c + c : c;
      const opens = text[i + mark.length] && !/\s/.test(text[i + mark.length]) && (c !== '_' || !isWord(text[i - 1])) && !(c === '~' && mark.length === 1);
      if (opens) {
        let end = text.indexOf(mark, Math.max(i + mark.length + 1, vain[mark] ?? 0));
        while (end > 0 && (/\s/.test(text[end - 1]) || (c === '_' && isWord(text[end + mark.length])) || (mark.length === 1 && text[end + 1] === c))) {
          end = text.indexOf(mark, end + (mark.length === 1 && text[end + 1] === c ? 2 : 1));
        }
        if (end < 0) vain[mark] = text.length;
        if (end > 0) {
          const tag = mark === '~~' ? 'del' : mark.length === 2 ? 'strong' : 'em';
          flush(i); out += `<${tag}>${inline(text.slice(i + mark.length, end), env, depth + 1)}</${tag}>`;
          i = end + mark.length; from = i; continue;
        }
      }
      i += mark.length; continue;
    }
    if (c === '\n') {
      if (/ {2,}$/.test(text.slice(Math.max(0, i - 4), i))) { flush(i); out += '<br>\n'; from = i + 1; }
      i += 1; continue;
    }
    i += 1;
  }
  flush(text.length);
  return out;
}

function address(href, env) {
  if (/^https?:\/\//i.test(href)) return { href, external: true };
  if (href.startsWith('#')) return { href: `#a-${slug(decode(href.slice(1)))}` };
  return env.link(decode(href)) ?? null;
}

const decode = (text) => { try { return decodeURIComponent(text); } catch { return text; } };

const cells = (line) => line.trim().replace(/^\||(?<!\\)\|$/g, '').split(/(?<!\\)\|/).map((c) => c.trim().replace(/\\\|/g, '|'));
const isRule = (line) => /^\s*\|?\s*:?-{1,}:?\s*(\|\s*:?-{1,}:?\s*)*\|?\s*$/.test(line) && line.includes('-');
const LIST = /^(\s*)([-*+]|\d{1,9}[.)])(\s+|$)(.*)$/;

function blocks(lines, env, depth = 0) {
  let out = '';
  for (let i = 0; i < lines.length;) {
    const line = lines[i];
    if (!line.trim()) { i += 1; continue; }

    const fence = /^\s*(`{3,}|~{3,})\s*([\w-]*)/.exec(line);
    if (fence) {
      let end = i + 1;
      while (end < lines.length && !lines[end].trim().startsWith(fence[1])) end += 1;
      out += `<pre tabindex="0"><code>${escape(lines.slice(i + 1, end).join('\n'))}</code></pre>\n`;
      i = end + 1; continue;
    }
    const head = /^(#{1,6})\s+(.*?)\s*#*$/.exec(line);
    if (head) {
      const text = plainText(head[2]);
      let id = `a-${slug(text)}`;
      for (let n = 1; env.ids.has(id); n += 1) id = `a-${slug(text)}-${n}`;
      env.ids.add(id);
      const level = Math.min(6, head[1].length);
      env.toc.push({ level, text, id });
      // The first heading of the first level is the title of the page already.
      if (level === 1 && env.skipTitle && env.toc.length === 1) { env.toc.pop(); env.skipTitle = false; i += 1; continue; }
      out += `<h${Math.max(2, level)} id="${escape(id)}">${inline(head[2], env)}</h${Math.max(2, level)}>\n`;
      i += 1; continue;
    }
    if (/^\s*([-*_])(\s*\1){2,}\s*$/.test(line)) { out += '<hr>\n'; i += 1; continue; }

    if (line.includes('|') && isRule(lines[i + 1] ?? '') && cells(line).length === cells(lines[i + 1]).length) {
      const align = cells(lines[i + 1]).map((c) => (/^:-*:$/.test(c) ? 'm' : /-:$/.test(c) ? 'z' : ''));
      const row = (text, tag) => {
        const own = cells(text);
        return `<tr>${align.map((a, n) => `<${tag}${a === 'z' ? ' class="z"' : ''}${tag === 'th' ? ' scope="col"' : ''}>${inline(own[n] ?? '', env)}</${tag}>`).join('')}</tr>`;
      };
      const start = i;
      i += 2;
      let body = '';
      while (i < lines.length && lines[i].includes('|') && lines[i].trim()) { body += `${row(lines[i], 'td')}\n`; i += 1; }
      out += `<div class="tabelle" tabindex="0" role="region" aria-label="Tabelle"><table><thead>${row(lines[start], 'th')}</thead><tbody>${body}</tbody></table></div>\n`;
      continue;
    }
    if (/^\s*>/.test(line) && depth < 8) {
      const part = [];
      while (i < lines.length && lines[i].trim() && (/^\s*>/.test(lines[i]) || part.length)) { part.push(lines[i].replace(/^\s*>\s?/, '')); i += 1; }
      out += `<blockquote>${blocks(part, env, depth + 1)}</blockquote>\n`; continue;
    }
    const item = LIST.exec(line);
    if (item && depth < 8) {
      const ordered = /\d/.test(item[2]);
      const base = item[1].length;
      const items = [];
      let loose = false;
      while (i < lines.length) {
        const m = LIST.exec(lines[i]);
        if (m && m[1].length <= base + 1 && /\d/.test(m[2]) === ordered) {
          const inner = m[1].length + m[2].length + Math.max(1, Math.min(4, m[3].length));
          const part = [m[4]];
          i += 1;
          while (i < lines.length) {
            if (!lines[i].trim()) {
              const next = lines[i + 1];
              if (next === undefined || !next.trim() || next.search(/\S/) < Math.min(inner, base + 2)) break;
              loose = true; part.push(''); i += 1; continue;
            }
            const indent = lines[i].search(/\S/);
            if (indent > base + 1) { part.push(lines[i].slice(Math.min(indent, inner))); i += 1; continue; }
            if (LIST.test(lines[i]) || startsBlock(lines[i])) break;
            part.push(lines[i].trim()); i += 1;
          }
          items.push(part);
        } else if (!lines[i].trim() && LIST.exec(lines[i + 1] ?? '')?.[1].length <= base + 1 && /\d/.test(LIST.exec(lines[i + 1])[2]) === ordered) {
          i += 1;
        } else break;
      }
      const body = items.map((part) => {
        const task = /^\[([ xX])\]\s+/.exec(part[0]);
        if (task) part[0] = part[0].slice(task[0].length);
        const box = task ? `<input type="checkbox" disabled${task[1] === ' ' ? '' : ' checked'}> ` : '';
        const inside = blocks(part, env, depth + 1);
        // A short point does not need a paragraph of its own.
        return `<li>${box}${loose ? inside : inside.replace(/^<p>([\s\S]*?)<\/p>\n?/, '$1')}</li>`;
      }).join('\n');
      const first = ordered ? parseInt(item[2], 10) : 1;
      out += ordered ? `<ol${first !== 1 ? ` start="${first}"` : ''}>${body}</ol>\n` : `<ul>${body}</ul>\n`;
      continue;
    }

    const part = [];
    while (i < lines.length && lines[i].trim() && (!part.length || !(startsBlock(lines[i]) || LIST.test(lines[i]) || (lines[i].includes('|') && isRule(lines[i + 1] ?? ''))))) {
      part.push(lines[i].replace(/^\s+/, '')); i += 1;
    }
    const alone = /^!\[[^\]]*\]\([^)]*\)$/.test(part.join('\n').trim());
    const text = inline(part.join('\n'), env);
    out += alone ? `${text}\n` : `<p>${text}</p>\n`;
  }
  return out;
}

const startsBlock = (line) => /^\s*(`{3,}|~{3,}|>)|^#{1,6}\s/.test(line);

export function markdown(source, { link = () => null, image = () => null, skipTitle = false } = {}) {
  const env = { link, image, skipTitle, ids: new Set(), toc: [] };
  const lines = String(source ?? '').replace(/\r\n?/g, '\n').replace(/^\ufeff/, '').replace(/^\s*<!--[\s\S]*?-->\s*/gm, '').replace(/\t/g, '    ').split('\n');
  const html = raw(blocks(lines, env));
  return { html, toc: env.toc };
}
