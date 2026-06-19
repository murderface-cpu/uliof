export const isEmail = (v) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(v || ''))
export const minLength = (n) => (v) => !v || String(v).length >= n || 'Too short'
export const required = (v) => (v !== null && v !== undefined && v !== '') || 'Required'

// Sanitise strings for HTML (XSS — emergency page accepts user input)
export const escapeHtml = (s) =>
  String(s || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
