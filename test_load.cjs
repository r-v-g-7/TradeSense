const mods = [
  'tree-sitter-go', 'tree-sitter-java', 'tree-sitter-javascript',
  'tree-sitter-php', 'tree-sitter-python', 'tree-sitter-typescript',
  'tree-sitter-r', 'tree-sitter-swift', 'tree-sitter-kotlin'
];
const base = './node_modules';
for (const m of mods) {
  try {
    require(base + '/' + m + '/bindings/node/index.js');
    console.log('OK: ' + m);
  } catch(e) {
    console.log('FAIL: ' + m + ' - ' + (e.code || e.message));
  }
}
