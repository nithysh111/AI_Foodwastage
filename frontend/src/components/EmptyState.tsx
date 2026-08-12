export default function EmptyState({ message }: { message: string }) {
  return (
    <div className="card border-dashed text-center text-sm text-slate-500">{message}</div>
  )
}
