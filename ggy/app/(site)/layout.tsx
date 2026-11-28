import "../landing.css";
import "../journal.css";
import "../cinema.css";
import "../sections.css";
import "../metal.css";
import "../site.css";
import { LandingNav } from "@/components/landing/landing-nav";
import { LandingFooter } from "@/components/landing/landing-sections";
import { Interactions } from "@/components/motion/interactions";
import { AnchorScroll } from "@/components/site/anchor-scroll";

/**
 * The chrome around the one page: the floating nav (its mark follows the
 * chapter being read), the footer, the pointer interactions and the
 * anchor glide that carries every in-page link.
 */
export default function SiteLayout({ children }: LayoutProps<"/">) {
  return (
    <div className="lp">
      <LandingNav />
      <main id="main" tabIndex={-1} className="outline-none">
        {children}
      </main>
      <LandingFooter />
      <AnchorScroll />
      <Interactions />
    </div>
  );
}
