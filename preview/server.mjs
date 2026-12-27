import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {marked} from 'marked';

const read = path => readFile(new URL(path, import.meta.url), 'utf8');
const server = createServer(async (request, response) => {
  const path = new URL(request.url, 'http://localhost').pathname;
  try {
    let body, type;
    if (['/', '/preview/', '/preview/index.html'].includes(path)) {
      const [shell, markdown] = await Promise.all([read('index.html'), read('../README.md')]);
      body = shell.replace('<!-- README -->', () => marked.parse(markdown, {gfm: true}));
      type = 'text/html';
    } else if (/^\/assets\/(hero|icons\/[a-z0-9-]+)\.svg$/.test(path)) {
      body = await read('..' + path);
      type = 'image/svg+xml';
    } else if (/^\/github-markdown-(light|dark)\.css$/.test(path)) {
      body = await read('node_modules/github-markdown-css' + path);
      type = 'text/css';
    } else {
      response.writeHead(404).end();
      return;
    }
    response.writeHead(200, {'Content-Type': type + '; charset=utf-8', 'Cache-Control':'no-store',
      'Content-Security-Policy': "default-src 'none'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'"});
    response.end(body);
  } catch (error) {
    console.error(error);
    response.writeHead(500).end('Preview unavailable. Check the server console.');
  }
});
server.listen(8770, '127.0.0.1', () => console.log('http://127.0.0.1:8770/'));
