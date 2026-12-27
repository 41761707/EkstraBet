import type { Metadata } from "next";

import { AgentParagraph } from "@/components/agents/AgentNotice";
import { AgentsCatalog } from "@/components/agents/AgentsCatalog";

export const metadata: Metadata = {
  title: "O agentach | EkstraBet",
  description:
    "Opis agentów kuponowych EkstraBet: Agent AKO, Agent Single i " +
    "Agent Double, progi kursów, dobór zdarzeń i bankroll.",
};

export default function AboutAgentsPage() {
  return (
    <div className="space-y-6">
      <header className="space-y-3">
        <h1 className="text-3xl font-bold text-text">O agentach</h1>
      </header>
      <AgentParagraph>
        Sekcja opisuje trzy konta systemowe: jak składają kupony, jakie
        mają progi kursu i liczbę zdarzeń, jak dobierają typy oraz jak liczą
        stawkę. Wyniki kuponów są na profilach agentów i w rankingu typerów.
      </AgentParagraph>
      <AgentParagraph>
        Mechanizm może ulec zmianie. Przy sprawdzaniu opisu porównaj go z
        aktualnymi zasadami publikacji.
      </AgentParagraph>
      <AgentsCatalog />
    </div>
  );
}
