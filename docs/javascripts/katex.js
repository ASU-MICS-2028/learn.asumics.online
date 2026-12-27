// Render only what Arithmatex marked as maths, so a "$32" in prose stays text.
document$.subscribe(({ body }) => {
  body.querySelectorAll(".arithmatex").forEach((el) =>
    renderMathInElement(el, {
      delimiters: [
        { left: "\\[", right: "\\]", display: true },
        { left: "\\(", right: "\\)", display: false },
      ],
    })
  );
});
