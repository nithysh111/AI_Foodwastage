export default function LoadingState({ message = 'Loading...' }: { message?: string }) {
  return (
    <div className="flex items-center justify-center py-16 text-sm text-slate-500">{message}</div>
  )
}
