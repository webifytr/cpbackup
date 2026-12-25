import { useEffect, useRef, useState } from "react"
import { ChevronDown, Database, Folder, Globe, Mail, ShieldCheck } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { Input } from "@/components/ui/input"
import { Switch } from "@/components/ui/switch"
import { formatBytes, type PieceGroup, type PieceItem } from "@/lib/api"
import { cn } from "@/lib/utils"

const looks: Record<string, { icon: typeof Globe; tone: string; hint: string }> = {
  site: { icon: Globe, tone: "bg-sky-50 text-sky-700", hint: "Web sitesinin dosyaları" },
  database: { icon: Database, tone: "bg-violet-50 text-violet-700", hint: "Yazılar, ürünler, üyeler ve ayarlar" },
  mail: { icon: Mail, tone: "bg-amber-50 text-amber-700", hint: "Posta kutularındaki iletiler" },
  ssl: { icon: ShieldCheck, tone: "bg-emerald-50 text-emerald-700", hint: "Alan adlarının kurulu sertifikaları" },
  other: { icon: Folder, tone: "bg-slate-100 text-slate-600", hint: "Ev dizinindeki diğer klasörler" },
}

type Props = {
  open: boolean
  account: string
  groups: PieceGroup[]
  note: string
  busy: boolean
  onClose: () => void
  onApply: (items: PieceItem[], preview: boolean, confirm: string) => void
}

export function PieceDialog({ open, account, groups, note, busy, onClose, onApply }: Props) {
  const [picked, setPicked] = useState<string[]>([])
  const [expanded, setExpanded] = useState<string[]>([])
  const [preview, setPreview] = useState(true)
  const [confirm, setConfirm] = useState("")

  useEffect(() => {
    if (!open) return
    setPicked([])
    setExpanded([])
    setPreview(true)
    setConfirm("")
  }, [open])

  function setItems(items: PieceItem[], on: boolean) {
    const paths = items.map((item) => item.path)
    setPicked((current) => {
      const rest = current.filter((path) => !paths.includes(path))
      return on ? [...rest, ...paths] : rest
    })
  }

  const chosen = groups.flatMap((group) => group.items).filter((item) => picked.includes(item.path))
  const total = chosen.reduce((sum, item) => sum + item.size_bytes, 0)

  return (
    <Dialog open={open} onOpenChange={(next) => !next && onClose()}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Parça geri yükleme</DialogTitle>
          <DialogDescription>Neyi geri yüklemek istediğinizi seçin. Seçmediğiniz bölümlere dokunulmaz.</DialogDescription>
        </DialogHeader>
        {note ? <p className="text-sm text-muted-foreground">{note}</p> : null}
        <div className="grid gap-2">
          {groups.map((group) => {
            const look = looks[group.id] || looks.other
            const Icon = look.icon
            const count = group.items.filter((item) => picked.includes(item.path)).length
            const all = count === group.items.length
            const isOpen = expanded.includes(group.id)
            return (
              <div key={group.id} className={cn("rounded-lg border", count > 0 && "border-primary bg-primary/5")}>
                <div className="flex items-center">
                  <label className="flex min-w-0 flex-1 cursor-pointer items-center gap-3 px-3 py-2.5">
                    <GroupCheck checked={all} partial={count > 0 && !all} onChange={() => setItems(group.items, !all)} />
                    <span className={cn("flex h-8 w-8 shrink-0 items-center justify-center rounded-lg", look.tone)}>
                      <Icon className="h-4 w-4" />
                    </span>
                    <span className="min-w-0 flex-1">
                      <span className="block text-sm font-medium">{group.label}</span>
                      <span className="block truncate text-xs text-muted-foreground">
                        {group.items.length === 1 ? group.items[0].label : count > 0 && !all ? `${count} / ${group.items.length} seçili` : look.hint}
                      </span>
                    </span>
                    <span className="shrink-0 text-xs text-muted-foreground">{formatBytes(group.size_bytes)}</span>
                  </label>
                  {group.items.length > 1 ? (
                    <button
                      type="button"
                      aria-expanded={isOpen}
                      onClick={() => setExpanded((current) => isOpen ? current.filter((id) => id !== group.id) : [...current, group.id])}
                      className="mr-2 flex h-8 shrink-0 items-center gap-1 rounded-md px-2 text-xs text-muted-foreground hover:bg-muted"
                    >
                      {group.items.length} öğe
                      <ChevronDown className={cn("h-4 w-4 transition-transform", isOpen && "rotate-180")} />
                    </button>
                  ) : null}
                </div>
                {isOpen ? (
                  <div className="max-h-48 overflow-auto border-t">
                    {group.items.map((item) => (
                      <label key={item.path} className="flex cursor-pointer items-center gap-3 px-3 py-1.5 text-sm hover:bg-muted/50">
                        <input type="checkbox" checked={picked.includes(item.path)} onChange={(event) => setItems([item], event.target.checked)} />
                        <span className="min-w-0 flex-1 truncate">{item.label}</span>
                        <span className="shrink-0 text-xs text-muted-foreground">{formatBytes(item.size_bytes)}</span>
                      </label>
                    ))}
                  </div>
                ) : null}
              </div>
            )
          })}
        </div>
        {groups.length > 0 ? (
          <div className="rounded-lg border px-3 py-2.5">
            <label className="flex cursor-pointer items-center justify-between gap-3">
              <span>
                <span className="block text-sm font-medium">Önce önizle</span>
                <span className="block text-xs text-muted-foreground">
                  {preview
                    ? "Seçilenler cpbackup-onizleme klasörüne çıkar. Canlı site değişmez."
                    : "Seçilenler canlı hesabın üzerine yazılır. Yedekten sonra eklenen dosyalar silinmez."}
                </span>
              </span>
              <Switch checked={preview} onCheckedChange={setPreview} />
            </label>
            {!preview ? (
              <Input
                className="mt-3"
                value={confirm}
                onChange={(event) => setConfirm(event.target.value)}
                placeholder={`Onay için hesap adını yazın: ${account}`}
                autoComplete="off"
              />
            ) : null}
          </div>
        ) : null}
        <DialogFooter className="items-center">
          <span className="mr-auto text-xs text-muted-foreground">
            {chosen.length ? `${chosen.length} öğe seçildi · ${formatBytes(total)}` : "Seçim yapılmadı"}
          </span>
          <Button variant="outline" onClick={onClose}>Vazgeç</Button>
          <Button disabled={busy || chosen.length === 0 || (!preview && confirm !== account)} onClick={() => onApply(chosen, preview, confirm)}>
            {preview ? "Önizle" : "Geri yükle"}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}

function GroupCheck({ checked, partial, onChange }: { checked: boolean; partial: boolean; onChange: () => void }) {
  const box = useRef<HTMLInputElement>(null)
  useEffect(() => {
    if (box.current) box.current.indeterminate = partial
  }, [partial])
  return <input ref={box} type="checkbox" checked={checked} onChange={onChange} />
}
