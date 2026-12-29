import { greet } from "./actions";

export default function Page() {
  return (
    <main style={{ fontFamily: "system-ui, sans-serif", padding: 32 }}>
      <h1>RSC Range</h1>
      <p>
        Deliberately vulnerable Next.js 15.5.6 / React 19.1.1. The page itself
        does nothing interesting — the bug is in the Flight decoder that handles
        the form post below.
      </p>
      <form action={greet}>
        <input name="name" defaultValue="student" />
        <button type="submit">Greet</button>
      </form>
    </main>
  );
}
