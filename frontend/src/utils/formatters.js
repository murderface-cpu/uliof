import { format, formatDistanceToNow, parseISO } from 'date-fns'

export const formatDate = (iso, fmt = 'dd MMM yyyy') => {
  if (!iso) return ''
  try { return format(typeof iso === 'string' ? parseISO(iso) : iso, fmt) } catch { return '' }
}

export const formatDateTime = (iso) => formatDate(iso, 'dd MMM yyyy · HH:mm')

export const fromNow = (iso) => {
  if (!iso) return ''
  try { return formatDistanceToNow(typeof iso === 'string' ? parseISO(iso) : iso, { addSuffix: true }) } catch { return '' }
}

export const formatPhone = (phone) => {
  if (!phone) return ''
  const digits = String(phone).replace(/\D/g, '')
  if (digits.length === 12 && digits.startsWith('254')) {
    return `+${digits.slice(0, 3)} ${digits.slice(3, 6)} ${digits.slice(6, 9)} ${digits.slice(9)}`
  }
  return phone
}

export const formatCaseNumber = (n) => n || '—'

export const truncate = (text, n = 140) => {
  if (!text) return ''
  return text.length > n ? text.slice(0, n - 1) + '…' : text
}

export const getErrorMessage = (err) => {
  if (!err) return ''
  if (err.response?.data?.message) return err.response.data.message
  if (err.response?.data?.detail) return err.response.data.detail
  if (err.message) return err.message
  return 'Unknown error'
}

export const getFieldErrors = (err) => err?.response?.data?.field_errors || {}
