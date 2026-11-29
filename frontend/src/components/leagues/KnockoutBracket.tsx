import type { ReactNode } from "react";

import { KnockoutTieCard } from "@/components/leagues/KnockoutTieCard";
import {
  BRACKET_CARD_WIDTH,
  BRACKET_COLUMN_GAP,
  BRACKET_ROW_GAP,
  bracketCardHeight,
  layoutBracket,
  type BracketCardBox,
  type BracketConnectorPath,
} from "@/lib/knockoutBracketLayout";
import type { BracketTieResponse, KnockoutBracketResponse } from "@/types/api";

const COLUMN_HEADER_HEIGHT = 28;
const THIRD_PLACE_CAPTION_HEIGHT = 16;
const THIRD_PLACE_CAPTION = "Mecz o 3. miejsce";

interface KnockoutBracketProps {
  brackets: KnockoutBracketResponse[];
  leagueId: number;
  seasonId: number;
}

interface BoardExtent {
  width: number;
  height: number;
  shift: number;
}

interface ThirdPlacePlacement {
  card: BracketCardBox;
  captionY: number;
}

/** Columns, tie cards, connectors and the third-place match for every bracket. */
export function KnockoutBracket({
  brackets,
  leagueId,
  seasonId,
}: KnockoutBracketProps) {
  if (brackets.length === 0) {
    return null;
  }

  return (
    <>
      {brackets.map((bracket) => (
        <BracketSection
          key={bracket.bracket_id}
          bracket={bracket}
          leagueId={leagueId}
          seasonId={seasonId}
        />
      ))}
    </>
  );
}

function BracketSection({
  bracket,
  leagueId,
  seasonId,
}: {
  bracket: KnockoutBracketResponse;
  leagueId: number;
  seasonId: number;
}) {
  const layout = layoutBracket(bracket.columns);
  const third = thirdPlacePlacement(bracket.columns, layout.cards, bracket.third_place);
  const extent = boardExtent(layout.cards, third);
  const ties = tiesById(bracket);

  return (
    <section className="space-y-3">
      <h2 className="text-lg font-semibold text-text">{bracket.title}</h2>
      {extent.width > 0 ? (
        <BracketCanvas
          bracket={bracket}
          cards={layout.cards}
          paths={layout.paths}
          third={third}
          extent={extent}
          ties={ties}
          leagueId={leagueId}
          seasonId={seasonId}
        />
      ) : null}
    </section>
  );
}

function BracketCanvas({
  bracket,
  cards,
  paths,
  third,
  extent,
  ties,
  leagueId,
  seasonId,
}: {
  bracket: KnockoutBracketResponse;
  cards: BracketCardBox[];
  paths: BracketConnectorPath[];
  third: ThirdPlacePlacement | null;
  extent: BoardExtent;
  ties: ReadonlyMap<string, BracketTieResponse>;
  leagueId: number;
  seasonId: number;
}) {
  return (
    // main ma overflow-x-hidden, więc poziomy scroll musi powstać tutaj.
    <div className="max-w-full overflow-x-auto">
      <div
        className="relative"
        style={{ width: extent.width, height: extent.height + COLUMN_HEADER_HEIGHT }}
      >
        <ColumnHeaders columns={bracket.columns} />
        <div
          className="absolute left-0"
          style={{ top: COLUMN_HEADER_HEIGHT, width: extent.width, height: extent.height }}
        >
          <BracketConnectors
            paths={paths}
            width={extent.width}
            height={extent.height}
            shift={extent.shift}
          />
          {cards.map((box) => (
            <PlacedTie
              key={box.tieId}
              box={box}
              shift={extent.shift}
              tie={ties.get(box.tieId)}
              leagueId={leagueId}
              seasonId={seasonId}
            />
          ))}
          {third && bracket.third_place ? (
            <ThirdPlaceCard
              placement={third}
              shift={extent.shift}
              tie={bracket.third_place}
              leagueId={leagueId}
              seasonId={seasonId}
            />
          ) : null}
        </div>
      </div>
    </div>
  );
}

function ColumnHeaders({
  columns,
}: {
  columns: KnockoutBracketResponse["columns"];
}) {
  return columns.map((column, index) => (
    <div
      key={column.depth}
      className={
        "absolute flex items-end justify-center pb-1 text-center " +
        "text-xs font-medium text-muted"
      }
      style={{
        left: index * (BRACKET_CARD_WIDTH + BRACKET_COLUMN_GAP),
        top: 0,
        width: BRACKET_CARD_WIDTH,
        height: COLUMN_HEADER_HEIGHT,
      }}
    >
      <span className="truncate">{column.stage_label}</span>
    </div>
  ));
}

function BracketConnectors({
  paths,
  width,
  height,
  shift,
}: {
  paths: BracketConnectorPath[];
  width: number;
  height: number;
  shift: number;
}) {
  return (
    <svg
      className="pointer-events-none absolute inset-0 h-full w-full"
      viewBox={`0 ${-shift} ${width} ${height}`}
      aria-hidden="true"
    >
      {paths.map((path, index) => (
        <path
          key={`${index}-${path.d}`}
          d={path.d}
          fill="none"
          strokeWidth="1.5"
          className={path.onChampionPath ? "stroke-accent" : "stroke-border"}
        />
      ))}
    </svg>
  );
}

function PlacedTie({
  box,
  shift,
  tie,
  leagueId,
  seasonId,
}: {
  box: BracketCardBox;
  shift: number;
  tie: BracketTieResponse | undefined;
  leagueId: number;
  seasonId: number;
}) {
  if (!tie) {
    return null;
  }
  return (
    <PlacedBox box={box} shift={shift}>
      <KnockoutTieCard tie={tie} leagueId={leagueId} seasonId={seasonId} />
    </PlacedBox>
  );
}

function ThirdPlaceCard({
  placement,
  shift,
  tie,
  leagueId,
  seasonId,
}: {
  placement: ThirdPlacePlacement;
  shift: number;
  tie: BracketTieResponse;
  leagueId: number;
  seasonId: number;
}) {
  return (
    <>
      <p
        className={
          "absolute z-10 flex items-center justify-center truncate " +
          "text-center text-xs leading-none text-muted"
        }
        style={{
          left: placement.card.x,
          top: placement.captionY + shift,
          width: placement.card.width,
          height: THIRD_PLACE_CAPTION_HEIGHT,
        }}
      >
        {THIRD_PLACE_CAPTION}
      </p>
      <PlacedBox box={placement.card} shift={shift}>
        <KnockoutTieCard tie={tie} leagueId={leagueId} seasonId={seasonId} />
      </PlacedBox>
    </>
  );
}

function PlacedBox({
  box,
  shift,
  children,
}: {
  box: BracketCardBox;
  shift: number;
  children: ReactNode;
}) {
  return (
    <div
      className="absolute z-10"
      style={{
        left: box.x,
        top: box.y + shift,
        width: box.width,
        height: box.height,
      }}
    >
      {children}
    </div>
  );
}

function tiesById(bracket: KnockoutBracketResponse): Map<string, BracketTieResponse> {
  const ties = new Map<string, BracketTieResponse>();
  for (const column of bracket.columns) {
    for (const tie of column.ties) {
      ties.set(tie.tie_id, tie);
    }
  }
  return ties;
}

function thirdPlacePlacement(
  columns: KnockoutBracketResponse["columns"],
  cards: readonly BracketCardBox[],
  third: BracketTieResponse | null,
): ThirdPlacePlacement | null {
  if (!third) {
    return null;
  }
  const columnIndex = Math.max(columns.length - 1, 0);
  const columnX = columnIndex * (BRACKET_CARD_WIDTH + BRACKET_COLUMN_GAP);
  const bottom = columnBottom(cards, columnX);
  const captionY = bottom === null ? 0 : bottom + BRACKET_ROW_GAP;
  return {
    captionY,
    card: {
      tieId: third.tie_id,
      x: columnX,
      y: captionY + THIRD_PLACE_CAPTION_HEIGHT,
      width: BRACKET_CARD_WIDTH,
      height: bracketCardHeight(third.matches.length, third.is_bye),
    },
  };
}

function columnBottom(cards: readonly BracketCardBox[], columnX: number): number | null {
  let bottom: number | null = null;
  for (const card of cards) {
    if (card.x !== columnX) {
      continue;
    }
    const cardBottom = card.y + card.height;
    bottom = bottom === null ? cardBottom : Math.max(bottom, cardBottom);
  }
  return bottom;
}

function boardExtent(
  cards: readonly BracketCardBox[],
  third: ThirdPlacePlacement | null,
): BoardExtent {
  const boxes = third ? [...cards, third.card] : [...cards];
  let minY = 0;
  let maxX = 0;
  let maxY = 0;
  for (const box of boxes) {
    minY = Math.min(minY, box.y);
    maxX = Math.max(maxX, box.x + box.width);
    maxY = Math.max(maxY, box.y + box.height);
  }
  if (third) {
    minY = Math.min(minY, third.captionY);
  }
  // Ujemne y z geometrii wychodzi ponad kolumnę. Przesunięcie trzyma je w polu sekcji.
  const shift = minY < 0 ? -minY : 0;
  return { width: maxX, height: maxY + shift, shift };
}
