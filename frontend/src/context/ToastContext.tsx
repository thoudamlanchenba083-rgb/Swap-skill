import { createContext, useCallback, useContext, useState, type ReactNode } from 'react'
import { CheckCircle2, XCircle } from 'lucide-react'

type Toast = { id: number; type: 'success' | 'error'; message: string }
const Ctx = createContext<{ toast: (type: Toast['type'], message: string) => void }>({ toast: () => {} })
export const useToast = () => useContext(Ctx)

export function ToastProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<Toast[]>([])

  const toast = useCallback((type: Toast['type'], message: string) => {
    const id = Date.now() + Math.random()
    setItems((t) => [...t, { id, type, message }])
    setTimeout(() => setItems((t) => t.filter((x) => x.id !== id)), 4000)
  }, [])

  return (
    <Ctx.Provider value={{ toast }}>
      {children}
      <div className="fixed right-4 top-4 z-[60] space-y-2">
        {items.map((t) => (
          <div key={t.id} className="flex items-center gap-2 rounded-lg border border-border bg-white px-4 py-3 text-sm shadow-lg">
            {t.type === 'success' ? <CheckCircle2 className="h-4 w-4 text-green-600" /> : <XCircle className="h-4 w-4 text-red-600" />}
            {t.message}
          </div>
        ))}
      </div>
    </Ctx.Provider>
  )
}
