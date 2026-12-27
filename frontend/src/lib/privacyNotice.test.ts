import { describe, expect, it } from "vitest";

import {
  PRIVACY_NOTICE_SECTIONS,
  PRIVACY_PATH,
} from "@/lib/privacyNotice";

const EXPECTED_SECTION_IDS = [
  "administrator",
  "zakres",
  "cele",
  "przechowywanie",
  "odbiorcy",
  "czas",
  "prawa",
  "dobrowolnosc",
] as const;

describe("privacyNotice", () => {
  it("exposes the public privacy path", () => {
    expect(PRIVACY_PATH).toBe("/prywatnosc");
  });

  it("keeps the required section ids in order", () => {
    expect(PRIVACY_NOTICE_SECTIONS.map((section) => section.id)).toEqual([
      ...EXPECTED_SECTION_IDS,
    ]);
  });

  it("gives every section a title and at least one paragraph", () => {
    for (const section of PRIVACY_NOTICE_SECTIONS) {
      expect(section.title.trim().length).toBeGreaterThan(0);
      expect(section.paragraphs.length).toBeGreaterThan(0);
      for (const paragraph of section.paragraphs) {
        expect(paragraph.trim().length).toBeGreaterThan(0);
      }
    }
  });
});
