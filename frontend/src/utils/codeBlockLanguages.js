/** lowlight common 包支持的语言及展示名 */
export const CODE_BLOCK_LANGUAGES = [
  { value: 'c', label: 'C' },
  { value: 'cpp', label: 'C++' },
  { value: 'csharp', label: 'C#' },
  { value: 'java', label: 'Java' },
  { value: 'javascript', label: 'JavaScript' },
  { value: 'typescript', label: 'TypeScript' },
  { value: 'python', label: 'Python' },
  { value: 'go', label: 'Go' },
  { value: 'rust', label: 'Rust' },
  { value: 'sql', label: 'SQL' },
  { value: 'bash', label: 'Bash' },
  { value: 'shell', label: 'Shell' },
  { value: 'php', label: 'PHP' },
  { value: 'ruby', label: 'Ruby' },
  { value: 'kotlin', label: 'Kotlin' },
  { value: 'swift', label: 'Swift' },
  { value: 'lua', label: 'Lua' },
  { value: 'r', label: 'R' },
  { value: 'css', label: 'CSS' },
  { value: 'scss', label: 'SCSS' },
  { value: 'less', label: 'Less' },
  { value: 'json', label: 'JSON' },
  { value: 'xml', label: 'XML / HTML' },
  { value: 'yaml', label: 'YAML' },
  { value: 'markdown', label: 'Markdown' },
  { value: 'arduino', label: 'Arduino' },
  { value: 'objectivec', label: 'Objective-C' },
  { value: 'perl', label: 'Perl' },
  { value: 'makefile', label: 'Makefile' },
  { value: 'graphql', label: 'GraphQL' },
  { value: 'wasm', label: 'WebAssembly' },
  { value: 'plaintext', label: 'Plain Text' },
]

export const DEFAULT_CODE_LANGUAGE = 'c'

export function languageLabel(value) {
  return CODE_BLOCK_LANGUAGES.find((l) => l.value === value)?.label || value || 'C'
}
