import assert from "node:assert/strict";
import { randomBytes } from "node:crypto";
import { mkdir } from "node:fs/promises";
import path from "node:path";
import test from "node:test";
import { chromium } from "playwright-core";
import { startFixture } from "./browser-fixture.mjs";

test("seller publishes a product and fulfils a mobile guest order", { timeout: 180000 }, async t => {
  const origin = await startFixture(t);
  const browser = await chromium.launch(process.env.CC_BROWSER ? { executablePath: process.env.CC_BROWSER } : { channel: "chrome" });
  t.after(() => browser.close());
  const errors = [];
  async function pageFor(width, height) {
    const context = await browser.newContext({ viewport: { width, height } });
    await context.route("**/*", route => new URL(route.request().url()).origin === origin ? route.continue() : route.abort());
    const page = await context.newPage();
    page.setDefaultTimeout(12000);
    page.on("pageerror", err => errors.push(err.message));
    return page;
  }
  async function verifyLayout(page, name) {
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), name + " horizontal overflow");
    if (process.env.CC_SCREENSHOTS) {
      await mkdir(process.env.CC_SCREENSHOTS, {recursive:true});
      await page.screenshot({ path:path.join(process.env.CC_SCREENSHOTS, name + ".png"), fullPage:true });
    }
  }
  const seller = await pageFor(1280, 800);
  const customer = await pageFor(390, 844);
  const password = randomBytes(18).toString("hex");
  const shop = "River Loom Studio";
  const item = "Indigo handwoven runner";
  const email = "seller@example.com";
  const button = (page, name) => page.getByRole("button", { name, exact: true });
  await seller.goto(origin + "/vendor/register");
  await seller.getByLabel("Email", {exact:true}).fill(email);
  await seller.getByLabel(/^Password/).fill(password);
  await seller.getByLabel("Business name").fill(shop);
  await seller.getByLabel("Business type").fill("Textiles");
  await seller.getByLabel(/^WhatsApp number/).fill("+12025550123");
  await button(seller, "Create my store").click();
  await button(seller, "Business profile").click();
  await seller.getByLabel("City", {exact:true}).fill("Hyderabad");
  await button(seller, "Save profile").click();
  await seller.getByText("Business profile updated.").waitFor();
  await button(seller, "Catalogue").click();
  await button(seller, "Add a product").click();
  await seller.getByLabel("Product name").fill(item);
  await seller.getByLabel("Category").fill("Home textiles");
  await seller.getByLabel(/^Selling price/).fill("850");
  await seller.getByLabel(/^Offer price/).fill("950");
  await button(seller, "Publish product").click();
  await seller.getByRole("alert").filter({hasText:"Offer price"}).waitFor();
  await seller.getByLabel(/^Offer price/).fill("750");
  const png = await seller.evaluate(() => {
    const canvas = document.createElement("canvas");
    canvas.width = 240; canvas.height = 180;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#354f72"; ctx.fillRect(0,0,240,180);
    for (let x=0; x<240; x+=8) { ctx.fillStyle="#b0b6a7"; ctx.fillRect(x,0,2,180); }
    for (let y=0; y<180; y+=6) { ctx.fillStyle="#d9d4bf88"; ctx.fillRect(0,y,240,2); }
    return canvas.toDataURL().split(",")[1];
  });
  await seller.getByLabel(/^Product image/).setInputFiles({ name:"weave.png", mimeType:"image/png", buffer:Buffer.from(png,"base64") });
  await button(seller, "Publish product").click();
  await seller.getByText("Product published.").waitFor();
  await button(seller, "Edit " + item).click();
  await seller.getByLabel("Description").fill("Handwoven cotton with an indigo stripe.");
  await button(seller, "Save product").click();
  await seller.getByText("Product updated.").waitFor();
  await verifyLayout(seller, "vendor-catalogue");
  await seller.setViewportSize({width:360,height:800});
  await verifyLayout(seller, "vendor-mobile");

  await customer.goto(origin + "/brand-board");
  await customer.getByLabel("Find a business").fill("River Loom");
  await button(customer, "Find stores").click();
  await customer.getByRole("link",{name:shop,exact:true}).click();
  await customer.getByRole("heading",{name:shop}).waitFor();
  await customer.getByRole("link",{name:item,exact:true}).waitFor();
  await verifyLayout(customer, "store-mobile");
  await customer.goto(origin);
  await customer.getByLabel("Search products").fill("indigo");
  await button(customer,"Search").click();
  await customer.getByRole("heading",{name:"Search results"}).waitFor();
  await verifyLayout(customer, "marketplace-mobile");
  const timings = [];
  for (let batch = 0; batch < 6; batch++) {
    const elapsed = await Promise.all(Array.from({length:4}, async () => {
      const started = performance.now();
      const res = await fetch(origin + "/api/v1/products?q=indigo&limit=12");
      assert.equal(res.status, 200);
      assert.equal((await res.json())[0].name, item);
      return performance.now() - started;
    }));
    timings.push(...elapsed);
  }
  timings.sort((a,b) => a-b);
  t.diagnostic("Loopback search, one product, 24 requests in batches of four, p95 " + Math.round(timings[22]) + " ms");
  await customer.getByRole("link",{name:item,exact:true}).click();
  await customer.getByText("Handwoven cotton with an indigo stripe.").waitFor();
  await customer.waitForFunction(() => Array.from(document.images).some(img => img.naturalWidth > 0 && img.alt.includes("Indigo")));
  await button(customer,"Order on WhatsApp").click();
  await customer.getByLabel("Your name").fill("Test buyer");
  await customer.getByLabel("Phone number").fill("+12025550125");
  await customer.getByLabel("Quantity").fill("2");
  await button(customer,"Create order").click();
  const handoff = customer.getByRole("link",{name:/Continue to WhatsApp/});
  const url = new URL(await handoff.getAttribute("href"));
  assert.equal(url.origin, "https://wa.me");
  assert.equal(url.pathname, "/12025550123");
  assert.ok(url.searchParams.get("text").includes(item));
  await verifyLayout(customer, "order-mobile");

  await button(seller,"Orders").click();
  await seller.getByLabel("Order status").selectOption("confirmed");
  await seller.getByText("Order status updated.").waitFor();
  await button(seller,"Log out").click();
  await seller.waitForURL("**/vendor/login");
  await seller.goto(origin + "/vendor/dashboard");
  await seller.waitForURL("**/vendor/login");
  await seller.getByLabel("Email").fill(email);
  await seller.getByLabel("Password").fill(password);
  await button(seller,"Sign in").click();
  await button(seller,"Retire " + item).click();
  await button(seller,"Confirm retirement").click();
  await seller.getByText("Product retired.").waitFor();
  await customer.goto(origin + "/?q=indigo");
  await customer.getByRole("heading",{name:"No matching products"}).waitFor();
  assert.deepEqual(errors, []);
});
