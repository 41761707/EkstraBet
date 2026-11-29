/** Card and connector geometry for one knockout bracket. */

export const BRACKET_CARD_WIDTH = 220;
export const BRACKET_COLUMN_GAP = 48;
export const BRACKET_ROW_GAP = 16;

const SINGLE_CARD_HEIGHT = 72;
const TWO_MATCH_CARD_HEIGHT = 104;
const SERIES_CARD_BASE = 48;
const SERIES_CARD_ROW = 20;

/** Fields the layout reads. A full tie response is assignable to this. */
export interface BracketLayoutTie {
  tie_id: string;
  is_bye: boolean;
  on_champion_path: boolean;
  feeder_tie_ids: readonly string[];
  matches: readonly unknown[];
}

export interface BracketLayoutColumn {
  ties: readonly BracketLayoutTie[];
}

export interface BracketCardBox {
  tieId: string;
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface BracketConnectorPath {
  d: string;
  onChampionPath: boolean;
}

export interface BracketLayout {
  cards: BracketCardBox[];
  paths: BracketConnectorPath[];
}

interface PlacedCard extends BracketCardBox {
  onChampionPath: boolean;
}

interface ColumnSlot {
  tie: BracketLayoutTie;
  feeders: PlacedCard[];
  height: number;
}

/**
 * Card height from the match count.
 * A bye stays short even when the match list is not empty.
 * Zero matches, a placeholder, uses that same short height.
 * The series formula starts at three matches.
 */
export function bracketCardHeight(matchCount: number, isBye: boolean): number {
  if (isBye || matchCount <= 1) {
    return SINGLE_CARD_HEIGHT;
  }
  if (matchCount === 2) {
    return TWO_MATCH_CARD_HEIGHT;
  }
  return SERIES_CARD_BASE + SERIES_CARD_ROW * matchCount;
}

/**
 * Place tie cards from left to right and build elbow connectors.
 * Columns stay in response order: earliest phase first, top tie first.
 * Third place is not a column tie; the caller positions that card.
 */
export function layoutBracket(columns: readonly BracketLayoutColumn[]): BracketLayout {
  const placed = new Map<string, PlacedCard>();
  const cards: BracketCardBox[] = [];
  const paths: BracketConnectorPath[] = [];

  for (const [columnIndex, column] of columns.entries()) {
    const laidOut = layoutColumn(column, columnIndex, placed);
    cards.push(...laidOut.cards);
    paths.push(...laidOut.paths);
  }

  return { cards, paths };
}

function layoutColumn(
  column: BracketLayoutColumn,
  columnIndex: number,
  placed: Map<string, PlacedCard>,
): BracketLayout {
  const x = columnIndex * (BRACKET_CARD_WIDTH + BRACKET_COLUMN_GAP);
  const slots = column.ties.map((tie) => ({
    tie,
    feeders: placedFeeders(tie.feeder_tie_ids, placed),
    height: bracketCardHeight(tie.matches.length, tie.is_bye),
  }));
  const positions = new Map<string, PlacedCard>();
  const alignedBottom = placeAligned(slots, x, positions);
  placeStacked(slots, x, alignedBottom, positions);

  const cards: BracketCardBox[] = [];
  const paths: BracketConnectorPath[] = [];
  for (const slot of slots) {
    const card = positions.get(slot.tie.tie_id);
    if (!card) {
      continue;
    }
    placed.set(card.tieId, card);
    cards.push(toBox(card));
    for (const feeder of slot.feeders) {
      paths.push({
        d: connectorPath(feeder, card),
        // Akcent tylko na drodze mistrza, nie na drugim półfinale tego samego finału.
        onChampionPath: feeder.onChampionPath && card.onChampionPath,
      });
    }
  }
  return { cards, paths };
}

function placeAligned(
  slots: readonly ColumnSlot[],
  x: number,
  positions: Map<string, PlacedCard>,
): number | null {
  let columnBottom: number | null = null;
  for (const slot of slots) {
    if (slot.feeders.length === 0) {
      continue;
    }
    const y = feederMidpoint(slot.feeders) - slot.height / 2;
    positions.set(slot.tie.tie_id, makeCard(slot, x, y));
    columnBottom = extendBottom(columnBottom, y, slot.height);
  }
  return columnBottom;
}

function placeStacked(
  slots: readonly ColumnSlot[],
  x: number,
  columnBottom: number | null,
  positions: Map<string, PlacedCard>,
): void {
  let bottom = columnBottom;
  for (const slot of slots) {
    if (slot.feeders.length > 0) {
      continue;
    }
    // Brak feedera na planszy układa kartę w stos. Półfinał ma rodzica w finale,
    // a w przykładzie i tak stoi od y = 0 — „rodzic” nie jest tu późniejszą parą.
    const y = bottom === null ? 0 : bottom + BRACKET_ROW_GAP;
    positions.set(slot.tie.tie_id, makeCard(slot, x, y));
    bottom = extendBottom(bottom, y, slot.height);
  }
}

function placedFeeders(
  feederIds: readonly string[],
  placed: ReadonlyMap<string, PlacedCard>,
): PlacedCard[] {
  const seen = new Set<string>();
  const feeders: PlacedCard[] = [];
  for (const feederId of feederIds) {
    if (seen.has(feederId)) {
      continue;
    }
    seen.add(feederId);
    const feeder = placed.get(feederId);
    if (feeder) {
      feeders.push(feeder);
    }
  }
  return feeders;
}

function feederMidpoint(feeders: readonly PlacedCard[]): number {
  const first = feeders[0];
  if (!first) {
    return 0;
  }
  let top = cardCenterY(first);
  let bottom = top;
  for (const feeder of feeders) {
    const center = cardCenterY(feeder);
    top = Math.min(top, center);
    bottom = Math.max(bottom, center);
  }
  return (top + bottom) / 2;
}

function cardCenterY(card: BracketCardBox): number {
  return card.y + card.height / 2;
}

function extendBottom(columnBottom: number | null, y: number, height: number): number {
  const bottom = y + height;
  if (columnBottom === null) {
    return bottom;
  }
  return Math.max(columnBottom, bottom);
}

function makeCard(slot: ColumnSlot, x: number, y: number): PlacedCard {
  return {
    tieId: slot.tie.tie_id,
    x,
    y,
    width: BRACKET_CARD_WIDTH,
    height: slot.height,
    onChampionPath: slot.tie.on_champion_path,
  };
}

function toBox(card: PlacedCard): BracketCardBox {
  return {
    tieId: card.tieId,
    x: card.x,
    y: card.y,
    width: card.width,
    height: card.height,
  };
}

function connectorPath(source: BracketCardBox, target: BracketCardBox): string {
  const sourceX = source.x + source.width;
  const elbowX = sourceX + BRACKET_COLUMN_GAP / 2;
  return [
    `M ${formatCoord(sourceX)} ${formatCoord(cardCenterY(source))}`,
    `H ${formatCoord(elbowX)}`,
    `V ${formatCoord(cardCenterY(target))}`,
    `H ${formatCoord(target.x)}`,
  ].join(" ");
}

function formatCoord(value: number): string {
  return String(Math.round(value * 100) / 100);
}
