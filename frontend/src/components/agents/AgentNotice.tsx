import type { ReactNode } from "react";

const PARAGRAPH_CLASS_NAME =
  "border-l-2 border-accent pl-3 text-justify text-sm leading-relaxed text-text sm:text-base";

export function AgentParagraph({ children }: { children: ReactNode }) {
  return <p className={PARAGRAPH_CLASS_NAME}>{children}</p>;
}

export function AgentSection({
  id,
  title,
  children,
}: {
  id: string;
  title: string;
  children: ReactNode;
}) {
  const headingId = `${id}-heading`;
  return (
    <section
      className="rounded-lg border border-border bg-surface p-5"
      aria-labelledby={headingId}
    >
      <h2
        id={headingId}
        className="border-b border-border pb-4 text-center text-xl font-semibold text-accent-text"
      >
        {title}
      </h2>
      <div className="mt-6 space-y-3">{children}</div>
    </section>
  );
}
