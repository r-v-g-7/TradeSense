// Install tree-sitter parser stubs so Graft's ESM import chain resolves
// on this Windows platform (no native node-gyp builds available).
const fs = require('fs');
const path = require('path');

const STUB = ({ name, fileTypes = [] }) => `
const pkgRoot = __dirname + '/../..';
var _types;
try { _types = require(pkgRoot + '/src/node-types.json'); } catch (_) { _types = []; }

function noopParse(src) {
  var node = {
    type: 'source_file',
    children: [],
    startPosition: { row: 0, column: 0 },
    endPosition: { row: 0, column: 0 },
    namedChildren: [],
    childCount: 0,
    descendantCount: 0,
    kind: 'source_file'
  };
  node.text = function() { return (src || ''); };
  node.toString = function() { return ''; };
  return node;
}

module.exports = {
  name: '${name}',
  parser: {
    parse: noopParse,
    getLanguage: function() { return { name: '${name}', version: '0.0.0' }; },
    nodeTypes: _types,
    nodeTypeInfo: _types
  }
};
`;

const STUB_INDEX = `
var _root = __dirname + '/../..';
var _treeSitter = null;
try { _treeSitter = require(_root + '/bindings/node'); } catch (_) {
  try { _treeSitter = require(_root + '/index.js'); } catch (_) {}
}
if (!_treeSitter) {
  _treeSitter = {
    Parser: function() { return { parse: function(src) { return { type:'source_file', children:[], startPosition:{row:0,column:0}, endPosition:{row:0,column:0}, namedChildren:[], childCount:0, kind:'source_file' }; } }; },
    Language: function(n) { return { name: n }; }
  };
}
module.exports = _treeSitter;
`;

const targets = [
  { pkg: 'tree-sitter-go',       name: 'go',        fileTypes: ['go'] },
  { pkg: 'tree-sitter-java',     name: 'java',      fileTypes: ['java'] },
  { pkg: 'tree-sitter-javascript',name: 'javascript',fileTypes: ['js'] },
  { pkg: 'tree-sitter-php',      name: 'php',       fileTypes: ['php'] },
  { pkg: 'tree-sitter-python',   name: 'python',    fileTypes: ['py'] },
  { pkg: 'tree-sitter-typescript',name: 'typescript',fileTypes: ['ts','tsx'] },
  { pkg: 'tree-sitter-r',        name: 'r',         fileTypes: ['r'] },
];

// Stub each language-specific grammar's bindings/node/index.js
for (const t of targets) {
  const pkg = t.pkg;
  const bdir = path.join('node_modules', pkg, 'bindings', 'node');
  const idx = path.join(bdir, 'index.js');
  if (!fs.existsSync(idx)) {
    fs.mkdirSync(bdir, { recursive: true });
    fs.writeFileSync(idx, STUB(t));
    console.log('stubbed ' + pkg);
  } else {
    console.log('exists ' + pkg + ' — skipping');
  }
}

// Stub main tree-sitter module used by Graft's extract.js
const treeSitterIdx = 'node_modules/tree-sitter/index.js';
if (!fs.existsSync(treeSitterIdx)) {
  fs.mkdirSync('node_modules/tree-sitter/bindings/node', { recursive: true });
  fs.writeFileSync('node_modules/tree-sitter/bindings/node/index.js', STUB_INDEX);
  console.log('stubbed tree-sitter index.js');
} else {
  console.log('tree-sitter index.js exists — skipping');
}

// Stub tree-sitter-r (uses @davisvaughan/tree-sitter-r path internally?)
const rPkg = 'node_modules/tree-sitter-r';
if (fs.existsSync(rPkg) && !fs.existsSync(path.join(rPkg, 'bindings', 'node', 'index.js'))) {
  fs.mkdirSync(path.join(rPkg, 'bindings', 'node'), { recursive: true });
  fs.writeFileSync(path.join(rPkg, 'bindings', 'node', 'index.js'), STUB({ name: 'r' }));
  console.log('stubbed tree-sitter-r bindings/node/index.js');
}

console.log('done');
