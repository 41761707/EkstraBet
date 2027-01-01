import {
  GOAL_BOX_WIDTH,
  PITCH_HEIGHT,
  PITCH_WIDTH,
  type FootballPitchMarker,
} from "@/components/matches/footballLineupModel";

interface FootballPitchProps {
  markers: FootballPitchMarker[];
}

const PITCH_CENTER_X = 34;
const MARKER_RADIUS = 2.6;
const NUMBER_FONT_SIZE = 2.3;
const NAME_FONT_SIZE = 2;
const NAME_OFFSET = 4.6;
const PENALTY_WIDTH = 40;
const PENALTY_HEIGHT = 16;
const GOAL_BOX_HEIGHT = 6;
const CENTER_CIRCLE_RADIUS = 9;
const CENTER_DOT_RADIUS = 0.6;
const PENALTY_SPOT_OFFSET = 11;

const PITCH_FILL = "#2f7d4a";
const PITCH_STRIPE = "#2a7344";
const LINE_STROKE = "#e8f5e9";
const MARKER_FILL = "#0f172a";
const MARKER_TEXT = "#f8fafc";
const NAME_FILL = "#f8fafc";
const NAME_STROKE = "#14532d";
const NAME_STROKE_WIDTH = 0.35;

function FootballPitchBoxes() {
  const penaltyX = (PITCH_WIDTH - PENALTY_WIDTH) / 2;
  const goalBoxX = (PITCH_WIDTH - GOAL_BOX_WIDTH) / 2;

  return (
    <g>
      <rect
        x={penaltyX}
        y={0.6}
        width={PENALTY_WIDTH}
        height={PENALTY_HEIGHT}
        fill="none"
        stroke={LINE_STROKE}
        strokeWidth={0.3}
      />
      <rect
        x={penaltyX}
        y={PITCH_HEIGHT - PENALTY_HEIGHT - 0.6}
        width={PENALTY_WIDTH}
        height={PENALTY_HEIGHT}
        fill="none"
        stroke={LINE_STROKE}
        strokeWidth={0.3}
      />
      <rect
        x={goalBoxX}
        y={0.6}
        width={GOAL_BOX_WIDTH}
        height={GOAL_BOX_HEIGHT}
        fill="none"
        stroke={LINE_STROKE}
        strokeWidth={0.3}
      />
      <rect
        x={goalBoxX}
        y={PITCH_HEIGHT - GOAL_BOX_HEIGHT - 0.6}
        width={GOAL_BOX_WIDTH}
        height={GOAL_BOX_HEIGHT}
        fill="none"
        stroke={LINE_STROKE}
        strokeWidth={0.3}
      />
      <circle
        cx={PITCH_CENTER_X}
        cy={PENALTY_SPOT_OFFSET}
        r={CENTER_DOT_RADIUS}
        fill={LINE_STROKE}
      />
      <circle
        cx={PITCH_CENTER_X}
        cy={PITCH_HEIGHT - PENALTY_SPOT_OFFSET}
        r={CENTER_DOT_RADIUS}
        fill={LINE_STROKE}
      />
    </g>
  );
}

function FootballPitchMarkings() {
  const centerY = PITCH_HEIGHT / 2;

  return (
    <g>
      <rect
        x={0}
        y={0}
        width={PITCH_WIDTH}
        height={PITCH_HEIGHT}
        fill={PITCH_FILL}
      />
      <rect
        x={0}
        y={0}
        width={PITCH_WIDTH}
        height={PITCH_HEIGHT / 2}
        fill={PITCH_STRIPE}
      />
      <rect
        x={0.6}
        y={0.6}
        width={PITCH_WIDTH - 1.2}
        height={PITCH_HEIGHT - 1.2}
        fill="none"
        stroke={LINE_STROKE}
        strokeWidth={0.4}
      />
      <line
        x1={0.6}
        y1={centerY}
        x2={PITCH_WIDTH - 0.6}
        y2={centerY}
        stroke={LINE_STROKE}
        strokeWidth={0.3}
      />
      <circle
        cx={PITCH_CENTER_X}
        cy={centerY}
        r={CENTER_CIRCLE_RADIUS}
        fill="none"
        stroke={LINE_STROKE}
        strokeWidth={0.3}
      />
      <circle
        cx={PITCH_CENTER_X}
        cy={centerY}
        r={CENTER_DOT_RADIUS}
        fill={LINE_STROKE}
      />
      <FootballPitchBoxes />
    </g>
  );
}

function FootballPitchPlayerMarker({
  marker,
}: {
  marker: FootballPitchMarker;
}) {
  const numberLabel = marker.number === null ? "" : String(marker.number);

  return (
    <g>
      <circle
        cx={marker.x}
        cy={marker.y}
        r={MARKER_RADIUS}
        fill={MARKER_FILL}
      />
      <text
        x={marker.x}
        y={marker.y}
        textAnchor="middle"
        dominantBaseline="central"
        fill={MARKER_TEXT}
        fontSize={NUMBER_FONT_SIZE}
        fontWeight={700}
      >
        {numberLabel}
      </text>
      <text
        x={marker.x}
        y={marker.y + NAME_OFFSET}
        textAnchor="middle"
        dominantBaseline="hanging"
        fill={NAME_FILL}
        fontSize={NAME_FONT_SIZE}
        fontWeight={700}
        stroke={NAME_STROKE}
        strokeWidth={NAME_STROKE_WIDTH}
        paintOrder="stroke"
      >
        {marker.name}
      </text>
    </g>
  );
}

export function FootballPitch({ markers }: FootballPitchProps) {
  return (
    <div className="mx-auto w-full overflow-visible rounded-xl border border-border bg-surface p-2">
      <svg
        viewBox={`0 0 ${PITCH_WIDTH} ${PITCH_HEIGHT}`}
        preserveAspectRatio="xMidYMid meet"
        className="h-auto w-full overflow-visible"
        role="img"
        aria-label="Ustawienie jedenastki na boisku"
      >
        <FootballPitchMarkings />
        {markers.map((marker) => (
          <FootballPitchPlayerMarker key={marker.playerKey} marker={marker} />
        ))}
      </svg>
    </div>
  );
}
