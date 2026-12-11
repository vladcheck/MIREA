import { chromium } from 'playwright';

// [popupId, viewportWidth, viewportHeight, outFileSuffix]
const shots = [
  ['order', 1440, 900, 'order'],
  ['prices', 1440, 900, 'prices'],
  ['consult', 1440, 900, 'consult'],
  ['write-author', 1440, 900, 'write-author'],
  ['menu', 390, 844, 'menu-mob'],
  ['order', 390, 844, 'order-mob'],
  ['prices', 390, 844, 'prices-mob'],
  ['consult', 390, 844, 'consult-mob'],
  ['write-author', 390, 844, 'write-author-mob'],
];

const designShots = [
  ['order', 1440, 900, 'order'],
  ['prices', 1440, 900, 'prices'],
  ['consult', 1440, 900, 'consult'],
  ['write-author', 1440, 900, 'write-author'],
  ['menu', 390, 844, 'menu-mob'],
  ['order', 390, 844, 'order-mob'],
  ['prices', 390, 844, 'prices-mob'],
  ['consult', 390, 844, 'consult-mob'],
  ['write-author', 390, 844, 'write-author-mob'],
];

const browser = await chromium.launch();
for (const [id, width, height, suffix] of shots) {
  const page = await browser.newPage({
    viewport: { width, height },
    deviceScaleFactor: 2,
  });
  await page.goto(`http://localhost:5173/wireframe/popups/${id}`);
  await page.waitForTimeout(800);
  await page.locator('.modal').screenshot({
    path: `../pr6/assets/crops/wfp-${suffix}.png`,
  });
  await page.close();
  console.log('shot', suffix);
}
for (const [id, width, height, suffix] of designShots) {
  const page = await browser.newPage({
    viewport: { width, height },
    deviceScaleFactor: 2,
  });
  await page.goto(`http://localhost:5173/full/popups/${id}`);
  await page.waitForTimeout(800);
  await page.locator('.modal').screenshot({
    path: `../pr6/assets/crops/wfd-${suffix}.png`,
  });
  await page.close();
  console.log('shot design', suffix);
}
await browser.close();
