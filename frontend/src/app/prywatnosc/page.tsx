import type { Metadata } from "next";

import {
  PRIVACY_NOTICE_SECTIONS,
  PRIVACY_NOTICE_UPDATED_ON,
} from "@/lib/privacyNotice";

export const metadata: Metadata = {
  title: "Prywatność | EkstraBet",
};

function formatNoticeDate(isoDate: string): string {
  const date = new Date(`${isoDate}T12:00:00`);
  if (Number.isNaN(date.getTime())) {
    return isoDate;
  }
  return date.toLocaleDateString("pl-PL", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
  });
}

function splitNoticeLabel(
  text: string,
): { label: string; body: string } | null {
  const match = text.match(/^([^:]{1,32}):\s+(.+)$/);
  if (!match || match[1].includes(".")) {
    return null;
  }
  return { label: `${match[1]}:`, body: match[2] };
}

function NoticeParagraph({ text }: { text: string }) {
  const labeled = splitNoticeLabel(text);
  return (
    <p className="border-l-2 border-accent pl-3 text-sm leading-relaxed text-text sm:text-base">
      {labeled ? (
        <>
          <span className="font-semibold text-accent-text">{labeled.label}</span>{" "}
          {labeled.body}
        </>
      ) : (
        text
      )}
    </p>
  );
}

export default function PrivacyNoticePage() {
  return (
    <div className="space-y-6">
      <header className="space-y-3">
        <h1 className="text-3xl font-bold text-text">Prywatność</h1>
        <p className="text-sm text-muted">
          Ostatnia aktualizacja: {formatNoticeDate(PRIVACY_NOTICE_UPDATED_ON)}
        </p>
      </header>

      {PRIVACY_NOTICE_SECTIONS.map((section) => (
        <section
          key={section.id}
          className="rounded-lg border border-border bg-surface p-5"
        >
          <h2 className="border-b border-border pb-4 text-center text-xl font-semibold text-accent-text">
            {section.title}
          </h2>
          <div className="mt-6 space-y-3">
            {section.paragraphs.map((paragraph) => (
              <NoticeParagraph key={paragraph} text={paragraph} />
            ))}
          </div>
        </section>
      ))}
    </div>
  );
}
