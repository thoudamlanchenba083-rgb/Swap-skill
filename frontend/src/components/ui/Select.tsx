import { forwardRef, type SelectHTMLAttributes } from 'react'

type Props = SelectHTMLAttributes<HTMLSelectElement> & { label?: string; error?: string }

export const Select = forwardRef<HTMLSelectElement, Props>(({ label, error, className = '', id, children, ...rest }, ref) => {
  const selectId = id ?? rest.name
  return (
    <div className="space-y-1">
      {label && <label htmlFor={selectId} className="block text-sm font-medium">{label}</label>}
      <select
        ref={ref}
        id={selectId}
        className={`w-full rounded-lg border bg-white px-3 py-2.5 text-sm outline-none focus:ring-2 focus:ring-brand/20 ${
          error ? 'border-red-500' : 'border-border'
        } ${className}`}
        {...rest}
      >
        {children}
      </select>
      {error && <p className="text-xs text-red-600">{error}</p>}
    </div>
  )
})
Select.displayName = 'Select'
export default Select
