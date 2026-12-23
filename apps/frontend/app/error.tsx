"use client";
export default function ErrorPage({ reset }: {reset: () => void}) {
  return <div role="alert" className="shell page"><div className="empty"><h1>Unable to load this page</h1><p>The service may be temporarily unavailable. Please try again.</p><button onClick={reset}>Try again</button></div></div>;
}
