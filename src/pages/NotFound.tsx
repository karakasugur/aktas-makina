// UKARAKAS 03.12.2026 - unknown addresses ask search engines not to index them (the server answers
// every address with the site, so without this Google could index error pages), Turkish texts.
import { Link } from "react-router-dom";
import { usePageTitle } from "@/lib/content";

const NotFound = () => {
  usePageTitle("Sayfa bulunamadı", { noIndex: true });

  return (
    <div className="flex min-h-screen items-center justify-center bg-muted">
      <div className="text-center">
        <h1 className="mb-4 text-4xl font-bold">404</h1>
        <p className="mb-4 text-xl text-muted-foreground">Aradığınız sayfa bulunamadı.</p>
        <Link to="/" className="text-primary underline hover:text-primary/90">
          Ana sayfaya dön
        </Link>
      </div>
    </div>
  );
};

export default NotFound;
