"use client";

import type { FootballMatchPeriodOption } from "@/components/matches/footballMatchPeriodStats";
import type { FootballMatchPeriod } from "@/types/api";

interface FootballMatchPeriodSwitcherProps {
  options: FootballMatchPeriodOption[];
  value: FootballMatchPeriod;
  onChange: (period: FootballMatchPeriod) => void;
}

const PILL_ACTIVE =
  "rounded-full bg-accent px-3 py-1.5 text-sm text-on-accent";
const PILL_IDLE =
  "rounded-full bg-surface px-3 py-1.5 text-sm text-muted transition hover:bg-surface-muted hover:text-text";
const PILL_DISABLED =
  "rounded-full bg-surface px-3 py-1.5 text-sm text-muted disabled:cursor-not-allowed disabled:opacity-60";

function pillClassName(isActive: boolean, isAvailable: boolean): string {
  if (!isAvailable) {
    return PILL_DISABLED;
  }
  if (isActive) {
    return PILL_ACTIVE;
  }
  return PILL_IDLE;
}

export function FootballMatchPeriodSwitcher({
  options,
  value,
  onChange,
}: FootballMatchPeriodSwitcherProps) {
  if (options.length === 0) {
    return null;
  }

  return (
    <div className="flex flex-wrap gap-2" role="group" aria-label="Okres meczu">
      {options.map((option) => {
        const isActive = option.id === value;
        return (
          <button
            key={option.id}
            type="button"
            aria-pressed={isActive}
            disabled={!option.isAvailable}
            onClick={() => onChange(option.id)}
            className={pillClassName(isActive, option.isAvailable)}
          >
            {option.label}
          </button>
        );
      })}
    </div>
  );
}
