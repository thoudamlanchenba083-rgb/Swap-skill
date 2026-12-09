import { forwardRef, type InputHTMLAttributes } from 'react'

type Props = InputHTMLAttributes<HTMLInputElement> & { label?: string; error?: string }

export const Input = forwardRef<HTMLInputElement, Props>(({ label, error, className = '', id, ...rest }, ref) => {
  const inputId = id ?? rest.name
  return (
    <div className="space-y-1">
      {label && <label htmlFor={inputId} className="block text-sm font-medium">{label}</label>}
      <input
        ref={ref}
        id={inputId}
        className={`w-full rounded-lg border bg-white px-3 py-2.5 text-sm outline-none transition focus:ring-2 focus:ring-brand/20 ${
          error ? 'border-red-500' : 'border-border'
        } ${className}`}
        {...rest}
      />
      {error && <p className="text-xs text-red-600">{error}</p>}
    </div>
  )
})
Input.displayName = 'Input'
export default Input
