import type { CSSProperties } from "react";
import { admissionSteps } from "@/content/ggy";
import { NoteRef } from "../primitives";

/**
 * The admission process as a stair: five steps set straight on the crimson,
 * each a step higher than the one before, from the application to the
 * Yatra itself. A large Garamond numeral heads each step on a hairline; no
 * cards, no vehicle. Each step rises into place in turn (the motion kit's
 * "rise", lib/motion/kit.ts).
 */
export function AdmissionPath() {
  return (
    <div className="x-climb">
      <ol className="x-climb__list">
        {admissionSteps.map((step, i) => (
          <li key={step.name} className="x-climb__step" style={{ "--i": i } as CSSProperties} data-m="rise" data-m-delay={String(i * 0.1)}>
            <p className="x-climb__n" aria-hidden="true">
              {i + 1}
            </p>
            <h4 className="x-climb__name">{step.name}</h4>
            <p className="x-climb__text">
              {step.text}
              {step.note ? <NoteRef id={step.note} /> : null}
            </p>
          </li>
        ))}
      </ol>
    </div>
  );
}
