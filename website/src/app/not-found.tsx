import Link from "next/link";

export default function NotFound() {
  return (
    <div className="mx-auto max-w-2xl px-4 py-24 text-center">
      <p className="text-6xl font-bold tracking-tight text-sky-500">404</p>
      <h1 className="mt-4 text-2xl font-bold">This page took a different degradation path</h1>
      <p className="mt-3 text-slate-500 dark:text-slate-400">
        The page you asked for doesn&apos;t exist. Maybe a link is stale — if so, please{" "}
        <a href="https://github.com/AdilShamim8/System-Design-For-AI/issues/new" target="_blank" rel="noopener noreferrer" className="text-sky-600 hover:underline dark:text-sky-400">report it</a>.
      </p>
      <div className="mt-8 flex flex-col items-center justify-center gap-3 sm:flex-row">
        <Link href="/" className="rounded-xl bg-sky-600 px-6 py-2.5 text-sm font-semibold text-white hover:bg-sky-700">Go home</Link>
        <Link href="/learn" className="rounded-xl border border-slate-300 px-6 py-2.5 text-sm font-semibold dark:border-slate-700">Browse chapters</Link>
      </div>
    </div>
  );
}
