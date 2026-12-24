/** Types generated from the API's Pydantic models. Run `pnpm contracts` after changing them. */
import type { components, paths } from "./api.gen";

export type { paths };

type Schemas = components["schemas"];
export type Approval = Schemas["Approval"];
export type ApprovalDecision = Schemas["ApprovalDecision"];
export type Artifact = Schemas["Artifact"];
export type ArtifactRecovery = Schemas["ArtifactRecovery"];
export type CreativeBrief = Schemas["CreativeBrief"];
export type Organization = Schemas["Organization"];
export type PageCopy = Schemas["PageCopy"];
export type PageLayout = Schemas["PageLayout"];
export type Problem = Schemas["Problem"];
export type Project = Schemas["Project"];
export type ProjectMaterial = Schemas["ProjectMaterial"];
export type ResearchDossier = Schemas["ResearchDossier"];
export type Run = Schemas["Run"];
export type RunStatus = Schemas["RunStatus"];
export type UXStrategy = Schemas["UXStrategy"];
export type VisualDirection = Schemas["VisualDirection"];
