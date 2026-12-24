import type { ResearchDossier, UXStrategy } from "@studio/schemas";

type Reference = UXStrategy["sections"][number]["traceability"][number];

/** Turns `need-2` into the need itself. Goals and needs are numbered from 1 in the research. */
export function referenceTexts(
  references: Reference[],
  dossier: ResearchDossier | undefined,
): string[] {
  const find = ({ kind, target_id }: Reference): string | undefined => {
    const position = Number(target_id.split("-").at(-1)) - 1;
    switch (kind) {
      case "business_goal":
        return dossier?.business_goals[position];
      case "audience_need":
        return dossier?.audience_needs[position];
      case "evidence":
        return dossier?.evidence?.find((item) => item.id === target_id)?.claim;
      case "finding":
        return dossier?.findings?.find((item) => item.id === target_id)?.statement;
      case "assumption":
        return dossier?.assumptions?.find((item) => item.id === target_id)?.statement;
    }
  };
  const texts = references.map((reference) => find(reference) ?? reference.rationale);
  return [...new Set(texts.map((text) => text.replace(/\.$/, "")))];
}
