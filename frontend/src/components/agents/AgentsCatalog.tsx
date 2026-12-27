import Link from "next/link";

import { AgentDocumentationCard } from "@/components/agents/AgentDocumentationCard";
import { AgentParagraph, AgentSection } from "@/components/agents/AgentNotice";
import {
  AGENT_DAY_LIMIT_ROWS,
  AGENT_DOCUMENTATION,
  SHARED_AGENT_SECTIONS,
} from "@/lib/agentDocumentation";

function DayLimitTable() {
  return (
    <div className="overflow-x-auto rounded-lg border border-border">
      <table className="min-w-full border-collapse text-left text-sm">
        <thead>
          <tr className="border-b border-border bg-surface-muted text-muted">
            <th className="px-3 py-2 font-medium">Mecze dnia</th>
            <th className="px-3 py-2 font-medium">Agent AKO</th>
            <th className="px-3 py-2 font-medium">Single i Double</th>
          </tr>
        </thead>
        <tbody>
          {AGENT_DAY_LIMIT_ROWS.map((row) => (
            <tr key={row.matches} className="border-b border-border text-text">
              <td className="px-3 py-2">{row.matches}</td>
              <td className="px-3 py-2">{row.ako}</td>
              <td className="px-3 py-2">{row.short}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function AgentsCatalog() {
  return (
    <div className="space-y-6">
      {SHARED_AGENT_SECTIONS.map((section) => (
        <AgentSection key={section.id} id={section.id} title={section.title}>
          {section.paragraphs.map((paragraph) => (
            <AgentParagraph key={paragraph}>{paragraph}</AgentParagraph>
          ))}
          {section.bullets.map((item) => (
            <AgentParagraph key={item}>{item}</AgentParagraph>
          ))}
          {section.id === "dzien" ? <DayLimitTable /> : null}
        </AgentSection>
      ))}
      <AgentSection id="agents" title="Trzej agenci">
        <AgentParagraph>
          Każde konto ma własny próg kursu, liczbę granych zdarzeń i limit dnia. Wyniki są
          na profilu i w{" "}
          <Link
            href="/typers"
            className="text-accent-text transition hover:text-accent-text-hover"
          >
            rankingu typerów
          </Link>
          .
        </AgentParagraph>
        <div className="space-y-6 pt-2">
          {AGENT_DOCUMENTATION.map((agent) => (
            <AgentDocumentationCard key={agent.username} agent={agent} />
          ))}
        </div>
      </AgentSection>
    </div>
  );
}
