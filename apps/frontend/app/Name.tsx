/** Shows a product or shop name without breaking words such as "T-Shirt" at the hyphen. */
export default function Name({ children }: { children: string }) {
  return children.split(/(\s+)/).map((word, i) => word.includes("-")
    ? <span key={i} className="whole">{word}</span> : word);
}
