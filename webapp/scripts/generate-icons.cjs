// One-off: render PWA icons from the SVG favicon.
const sharp = require("sharp");
const path = require("path");
const fs = require("fs");

const PUBLIC = path.resolve(__dirname, "..", "public");
const SRC_SVG = path.join(PUBLIC, "favicon.svg");

(async () => {
  const svg = fs.readFileSync(SRC_SVG);

  await sharp(svg, { density: 384 }).resize(192, 192).png().toFile(path.join(PUBLIC, "icon-192.png"));
  await sharp(svg, { density: 1024 }).resize(512, 512).png().toFile(path.join(PUBLIC, "icon-512.png"));

  // Maskable: pad inner art to 80% of canvas (Android safe zone) on the brand background.
  const innerSize = Math.round(512 * 0.8);
  const inner = await sharp(svg, { density: 1024 }).resize(innerSize, innerSize).png().toBuffer();
  await sharp({
    create: {
      width: 512,
      height: 512,
      channels: 4,
      background: { r: 247, g: 200, b: 208, alpha: 1 },
    },
  })
    .composite([{ input: inner, top: (512 - innerSize) >> 1, left: (512 - innerSize) >> 1 }])
    .png()
    .toFile(path.join(PUBLIC, "icon-maskable-512.png"));

  await sharp(svg, { density: 720 }).resize(180, 180).png().toFile(path.join(PUBLIC, "apple-touch-icon.png"));

  console.log("Generated icons in", PUBLIC);
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
