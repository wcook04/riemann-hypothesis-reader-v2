// Some archival notation has no plain-text equivalent in Pandoc. Render its
// preserved delimiters with the same tokenizer and KaTeX renderer as the record.
import { Fragment } from "react";
import { ArchiveMath } from "../archive/Rich";
import { protectMath } from "../archive/protectMath";

export default function MathSnippet({ value }: { value: string }) {
  const { text, spans } = protectMath(value);
  return (
    <>
      {text.split(/(\uE000\d+\uE001|\uE002\d+\uE003)/gu).map((token, index) => {
        if (!/^[\uE000\uE002]/u.test(token))
          return <Fragment key={index}>{token}</Fragment>;
        const span = spans[Number(token.slice(1, -1))];
        return <ArchiveMath key={index} tex={span.tex} />;
      })}
    </>
  );
}
