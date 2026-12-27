import Link from "next/link";

import { AgentParagraph } from "@/components/agents/AgentNotice";
import type { AgentDocumentation } from "@/lib/agentDocumentation";

interface AgentDocumentationCardProps {
  agent: AgentDocumentation;
}

export function AgentDocumentationCard({ agent }: AgentDocumentationCardProps) {
  return (
    <article
      id={agent.username}
      className="space-y-3 rounded-lg border border-border bg-surface-muted p-4"
    >
      <div className="space-y-1 text-center">
        <h3 className="text-lg font-semibold text-accent-text">
          {agent.displayName}
        </h3>
        <p className="font-mono text-xs text-subtle">{agent.username}</p>
      </div>
      <AgentParagraph>{agent.purpose}</AgentParagraph>
      <dl className="grid gap-2 sm:grid-cols-2">
        {agent.rules.map((rule) => (
          <div
            key={rule.label}
            className="rounded-lg border border-border bg-surface px-3 py-2"
          >
            <dt className="text-xs text-muted">{rule.label}</dt>
            <dd className="text-sm font-medium text-text">{rule.value}</dd>
          </div>
        ))}
      </dl>
      {agent.playNotes.map((note) => (
        <AgentParagraph key={note}>{note}</AgentParagraph>
      ))}
      {agent.limitations.map((note) => (
        <AgentParagraph key={note}>{note}</AgentParagraph>
      ))}
      <AgentParagraph>
        Kupony i saldo:{" "}
        <Link
          href={`/profile/${agent.username}`}
          className="text-accent-text transition hover:text-accent-text-hover"
        >
          profil {agent.username}
        </Link>
        .
      </AgentParagraph>
    </article>
  );
}
