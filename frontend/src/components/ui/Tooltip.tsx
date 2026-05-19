import * as RadixTooltip from '@radix-ui/react-tooltip'
import { cn } from '../../lib/cn'

export { RadixTooltip as TooltipPrimitive }

export function TooltipProvider({ children }: { children: React.ReactNode }) {
  return (
    <RadixTooltip.Provider delayDuration={400} skipDelayDuration={100}>
      {children}
    </RadixTooltip.Provider>
  )
}

export function Tooltip({
  children,
  content,
  side = 'bottom',
}: {
  children: React.ReactNode
  content: string
  side?: 'top' | 'bottom' | 'left' | 'right'
}) {
  return (
    <RadixTooltip.Root>
      <RadixTooltip.Trigger asChild>{children}</RadixTooltip.Trigger>
      <RadixTooltip.Portal>
        <RadixTooltip.Content
          side={side}
          sideOffset={6}
          className={cn(
            'z-50 px-2.5 py-1 rounded-md',
            'text-[10px] font-mono tracking-[0.06em] uppercase text-muted',
            'bg-elevated border border-line-warm shadow-float',
          )}
        >
          {content}
          <RadixTooltip.Arrow className="fill-line-warm" width={8} height={4} />
        </RadixTooltip.Content>
      </RadixTooltip.Portal>
    </RadixTooltip.Root>
  )
}
