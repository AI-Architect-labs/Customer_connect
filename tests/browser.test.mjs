import assert from "node:assert/strict";
import { randomBytes } from "node:crypto";
import { mkdir, readFile } from "node:fs/promises";
import { createRequire } from "node:module";
import path from "node:path";
import test from "node:test";
import { chromium } from "playwright-core";
import { startFixture } from "./browser-fixture.mjs";

const axe = createRequire(import.meta.url).resolve("axe-core/axe.min.js");

test("seller and guest complete orders, enquiries, tracking and feedback", { timeout: 300000 }, async t => {
  const { origin, domain } = await startFixture(t);
  const browser = await chromium.launch(process.env.CC_BROWSER ? { executablePath: process.env.CC_BROWSER } : { channel: "chrome" });
  t.after(() => browser.close());
  const errors = [];
  async function pageFor(width, height) {
    const context = await browser.newContext({ viewport: { width, height } });
    await context.route("**/*", route => {
      const { host } = new URL(route.request().url());
      return host === new URL(origin).host || host === domain || host.endsWith("." + domain) ? route.continue() : route.abort();
    });
    const page = await context.newPage();
    page.setDefaultTimeout(12000);
    page.on("pageerror", err => errors.push(err.message));
    page.on("console", entry => { if (/Content Security Policy|hydrat/i.test(entry.text())) errors.push(entry.text()); });
    return page;
  }
  // Words must stay whole, including hyphenated ones such as "T-Shirt".
  async function verifyWords(page, name) {
    const split = await page.evaluate(() => {
      const found = [], walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      while (walker.nextNode()) {
        const node = walker.currentNode;
        if (node.parentElement.closest("script, style, .srOnly, .facts, textarea")) continue;
        for (const word of node.data.matchAll(/\S+/g)) {
          const range = document.createRange();
          range.setStart(node, word.index); range.setEnd(node, word.index + word[0].length);
          if (new Set([...range.getClientRects()].filter(box => box.width).map(box => Math.round(box.top))).size > 1) found.push(word[0]);
        }
      }
      return found;
    });
    assert.deepEqual(split, [], name + " splits words");
  }
  async function verifyLayout(page, name) {
    await verifyWords(page, name);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), name + " horizontal overflow");
    // Evaluate through the test protocol: the page's own policy blocks foreign scripts.
    await page.evaluate(source => { if (!window.axe) (0, eval)(source); }, await readFile(axe, "utf8"));
    const { violations } = await page.evaluate(() => window.axe.run(document, { runOnly: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"] }));
    assert.deepEqual(violations.map(item => [item.id, item.nodes.map(node => node.target.join(" "))]), [], name + " accessibility");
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
  const logoPng = Buffer.from(await seller.evaluate(() => {
    const canvas = document.createElement("canvas");
    canvas.width = 300; canvas.height = 120;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#a63e25"; ctx.fillRect(0, 0, 300, 120);
    return canvas.toDataURL().split(",")[1];
  }), "base64");
  await seller.getByLabel(/^Shop logo/).setInputFiles({ name:"logo.png", mimeType:"image/png", buffer:logoPng });
  await button(seller, "Save profile").click();
  await seller.getByAltText("Current logo").waitFor();
  assert.equal(await seller.getByAltText("Current logo").evaluate(async img => { await img.decode(); return img.naturalWidth; }), 300);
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
  // A 20-megapixel phone photo exceeds both API limits until the form shrinks it.
  const photo = Buffer.from(await seller.evaluate(() => {
    const canvas = document.createElement("canvas");
    canvas.width = 5200; canvas.height = 3900;
    const ctx = canvas.getContext("2d");
    const pixels = ctx.createImageData(5200, 3900);
    for (let i = 0; i < pixels.data.length; i += 4) {
      pixels.data[i] = 40 + Math.random() * 90; pixels.data[i+1] = 70 + Math.random() * 90;
      pixels.data[i+2] = 120 + Math.random() * 90; pixels.data[i+3] = 255;
    }
    ctx.putImageData(pixels, 0, 0);
    return canvas.toDataURL("image/jpeg", .85).split(",")[1];
  }), "base64");
  assert.ok(photo.length > 5 * 1024 * 1024);
  await seller.getByLabel(/^Product image/).setInputFiles({ name:"phone.jpg", mimeType:"image/jpeg", buffer:photo });
  await button(seller, "Save product").click();
  await seller.getByText("Product updated.").waitFor();
  assert.deepEqual(await seller.locator("img.thumb").evaluate(async img => { await img.decode(); return [img.naturalWidth, img.naturalHeight]; }), [1920, 1440]);
  await verifyLayout(seller, "vendor-catalogue");
  await seller.setViewportSize({width:360,height:800});
  await verifyLayout(seller, "vendor-mobile");

  await customer.goto(origin + "/brand-board");
  await customer.getByLabel("Find a business").fill("River Loom");
  await button(customer, "Find stores").click();
  await customer.getByRole("link",{name:shop,exact:true}).click();
  await customer.getByRole("heading",{name:shop}).waitFor();
  await customer.getByRole("link",{name:item,exact:true}).waitFor();
  assert.ok(await customer.locator(".storeHead img").evaluate(async img => { await img.decode(); return img.naturalWidth === 300; }));
  await verifyLayout(customer, "store-mobile");
  await customer.goto(origin);
  await customer.getByRole("heading",{name:"How ordering works"}).waitFor();
  await verifyLayout(customer, "home-mobile");
  for (const width of [320, 375, 540, 541, 750, 751, 800, 1024, 1280, 1536, 1920]) {
    await customer.setViewportSize({width,height:844});
    const [lines, gap] = await customer.locator(".heroCopy em").evaluate(em => [em.getClientRects().length,
      em.closest(".heroTitle").getBoundingClientRect().right - em.getBoundingClientRect().right]);
    assert.equal(lines, 1, "headline word breaks at " + width);
    assert.ok(gap >= 0, "headline overflows at " + width);
  }
  await customer.setViewportSize({width:390,height:844});
  await customer.getByRole("navigation",{name:"Categories"}).getByRole("link",{name:"Home textiles"}).click();
  await customer.getByRole("heading",{name:"Home textiles", level:2}).waitFor();
  await customer.getByText("Price, type and sorting").click();
  await customer.getByLabel("Lowest price (₹)").fill("800");
  await button(customer,"Search").click();
  await customer.getByRole("heading",{name:"No matching products"}).waitFor();
  await customer.getByRole("link",{name:"Clear search and filters"}).click();
  await customer.getByRole("heading",{name:"How ordering works"}).waitFor();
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

  // Tracking: the private token stays in the fragment and survives a reload.
  await customer.getByRole("link",{name:"Track progress"}).click();
  await customer.waitForURL(/\/track#[\w-]{43}$/);
  const firstLink = customer.url();
  await customer.getByRole("heading",{name:"Order placed", level:1}).waitFor();
  assert.equal(await customer.locator('[aria-current="step"]').innerText().then(text => text.split("\n")[0]), "Order placed");
  assert.ok(!(await customer.locator("main").innerText()).includes("2025550125"), "tracking page exposes the customer's phone");
  await verifyLayout(customer, "track-mobile");

  await seller.setViewportSize({width:1280,height:800});
  await button(seller,"Orders").click();
  await button(seller,"Confirm order CC-1").click();
  await seller.getByText("Progress updated.").waitFor();
  await seller.getByText("History and more options").click();
  await seller.getByLabel("Status").selectOption("preparing");
  await seller.getByLabel(/^Note for the customer/).fill("Wrapping it this evening.");
  await button(seller,"Save update").click();
  await seller.locator(".badge").filter({hasText:"Preparing"}).waitFor();
  await verifyLayout(seller, "vendor-orders");
  await seller.setViewportSize({width:360,height:800});
  await verifyLayout(seller, "vendor-orders-mobile");
  await seller.setViewportSize({width:1280,height:800});

  await button(customer,"Refresh").click();
  await customer.getByRole("heading",{name:"Preparing", level:1}).waitFor();
  await customer.getByText("Wrapping it this evening.").waitFor();
  assert.equal(await customer.getByRole("button",{name:/Cancel this/}).count(), 0);

  // A replacement link disables the first one.
  await button(seller,"Create a new link").click();
  await button(seller,"Replace link").click();
  const sendLink = await seller.getByRole("link",{name:/Send on WhatsApp/}).getAttribute("href");
  const secondLink = new URL(sendLink).searchParams.get("text").match(/https?:\S+/)[0];
  await customer.reload();
  await customer.getByRole("heading",{name:"Unable to open this order"}).waitFor();
  assert.notEqual(secondLink, firstLink);
  await customer.goto(origin + "/track");
  await customer.getByRole("heading",{name:"Saved on this device"}).waitFor();
  await customer.getByLabel("Tracking link").fill(secondLink);
  await button(customer,"Open order").click();
  await customer.getByRole("heading",{name:"Preparing", level:1}).waitFor();

  for (const [action, label] of [["Mark ready for dispatch","Ready for dispatch"],["Send out for delivery","Out for delivery"],["Mark delivered","Delivered"]]) {
    await button(seller, action + " CC-1").click();
    await seller.locator(".badge").filter({hasText:label}).waitFor();
  }
  await button(customer,"Refresh").click();
  await customer.getByRole("heading",{name:"Delivered", level:1}).waitFor();
  await customer.setViewportSize({width:1280,height:800});
  await verifyLayout(customer, "track-delivered");
  await customer.setViewportSize({width:390,height:844});
  await customer.getByRole("radio",{name:/Good/}).check();
  await customer.getByLabel(/^What should we improve/).fill("Show more colours.");
  await button(customer,"Send feedback").click();
  await customer.getByRole("heading",{name:"Thank you"}).waitFor();
  await customer.reload();
  await customer.getByText("You have already sent feedback").waitFor();
  await button(seller,"Feedback").click();
  await seller.getByText("Show more colours.").waitFor();
  await button(seller,"Give feedback").click();
  await seller.getByRole("radio",{name:/Excellent/}).check();
  await verifyLayout(seller, "vendor-feedback");
  await button(seller,"Send feedback").click();
  await seller.getByRole("heading",{name:"Thank you"}).waitFor();

  // Services are enquiries with their own steps, and a guest can withdraw one.
  await button(seller,"Catalogue").click();
  await button(seller,"Add a product").click();
  await seller.getByLabel("What are you listing?").selectOption("service");
  await seller.getByLabel("Service name").fill("Room styling visit");
  await seller.getByLabel(/^Starting price/).fill("2500");
  await button(seller,"Publish product").click();
  await seller.getByText("Product published.").waitFor();
  await customer.goto(origin + "/?kind=service");
  await customer.getByRole("link",{name:"Room styling visit",exact:true}).click();
  await button(customer,"Enquire on WhatsApp").click();
  await customer.getByLabel("Your name").fill("Test buyer");
  await customer.getByLabel("Phone number").fill("+12025550125");
  await customer.getByLabel(/^Preferred date/).fill(new Date(Date.now() + 5 * 864e5).toISOString().slice(0, 10));
  await verifyLayout(customer, "enquiry-form-mobile");
  await button(customer,"Send enquiry").click();
  await customer.getByRole("link",{name:"Track progress"}).click();
  await customer.getByRole("heading",{name:"Enquiry sent", level:1}).waitFor();
  await button(seller,"Orders").click();
  await seller.getByRole("button",{name:/^Accept enquiry/}).waitFor();
  await button(customer,"Cancel this enquiry").click();
  await customer.getByLabel(/^Reason/).fill("Plans changed.");
  await button(customer,"Confirm cancellation").click();
  await customer.getByRole("heading",{name:"Cancelled", level:1}).waitFor();
  await seller.getByRole("button",{name:/^Accept enquiry/}).click();
  await seller.getByRole("alert").filter({hasText:/\w/}).waitFor();
  await seller.getByLabel("Show").selectOption("finished");
  await seller.locator(".badge").filter({hasText:"Cancelled"}).waitFor();

  await customer.goto(origin + "/feedback");
  await verifyLayout(customer, "feedback-mobile");
  await customer.getByRole("radio",{name:/Okay/}).first().check();
  await button(customer,"Send feedback").click();
  await customer.getByRole("heading",{name:"Thank you"}).waitFor();
  await customer.goto(origin + "/track");
  await customer.getByRole("heading",{name:"Saved on this device"}).waitFor();
  await verifyLayout(customer, "saved-orders-mobile");

  const newPassword = randomBytes(18).toString("hex");
  await button(seller,"Business profile").click();
  await seller.getByLabel("Current password").fill(password);
  await seller.getByLabel(/^New password/).fill(newPassword);
  await seller.getByLabel("Repeat new password").fill(newPassword);
  await button(seller,"Change password").click();
  await seller.getByText("Password changed.").waitFor();
  await verifyLayout(seller, "vendor-profile");
  await seller.getByLabel("Remove the current logo").check();
  await button(seller,"Save profile").click();
  await seller.getByAltText("Current logo").waitFor({state:"detached"});
  await button(seller,"Log out").click();
  await seller.waitForURL("**/vendor/login");
  await seller.goto(origin + "/vendor/dashboard");
  await seller.waitForURL("**/vendor/login");
  await seller.getByLabel("Email").fill(email);
  await verifyLayout(seller, "vendor-login");
  await seller.getByLabel("Password").fill(newPassword);
  await button(seller,"Sign in").click();
  await button(seller,"Catalogue").click();

  // The shop's own address shows only that shop. The marketplace keeps everything else.
  const shopOrigin = "http://river-loom-studio." + domain;
  const main = "http://" + domain;
  assert.equal(await seller.getByRole("link",{name:/View storefront/}).getAttribute("href"), shopOrigin);
  assert.equal(new URL(secondLink).origin, shopOrigin);
  const rival = await (await fetch(origin + "/api/v1/auth/register/vendor", { method:"POST", headers:{"Content-Type":"application/json"},
    body:JSON.stringify({ email:"rival@example.com", password:randomBytes(18).toString("hex"), business_name:"Sri Venkateshwara Agro-Fertilizers & Refrigeration", business_type:"Textiles", whatsapp_number:"+12025550124" }) })).json();
  const rivalItem = await (await fetch(origin + "/api/v1/products", { method:"POST", headers:{"Content-Type":"application/json", Authorization:"Bearer " + rival.access_token},
    body:JSON.stringify({ name:"Men's Casual Cotton T-Shirt", selling_price:"100", description:"Comfortable everyday men's cotton T-shirt with a modern casual design." }) })).json();
  const shopper = await pageFor(390, 844);
  await shopper.goto(shopOrigin);
  await shopper.getByRole("heading",{name:shop, level:1}).waitFor();
  assert.equal(await shopper.title(), shop);
  assert.equal(await shopper.locator("header .brand").innerText(), shop);
  assert.deepEqual(await shopper.locator("a").evaluateAll((links, own) => links.map(a => new URL(a.href)).filter(url => url.origin !== own).map(url => url.href), shopOrigin), [main + "/"]);
  assert.equal(await shopper.getByText("Casual Cotton").count(), 0);
  await verifyLayout(shopper, "shop-address-mobile");
  await shopper.getByLabel("Search this store").fill("indigo");
  await button(shopper,"Search catalogue").click();
  await shopper.waitForURL(shopOrigin + "/?q=indigo");
  await shopper.getByRole("link",{name:item,exact:true}).click();
  await shopper.getByRole("heading",{name:item, level:1}).waitFor();
  assert.ok(shopper.url().startsWith(shopOrigin + "/products/"));
  assert.equal(await shopper.title(), item + " · " + shop);
  await shopper.waitForFunction(() => document.querySelector(".detail img")?.naturalWidth > 0);
  await button(shopper,"Order on WhatsApp").click();
  await shopper.getByLabel("Your name").fill("Shop visitor");
  await shopper.getByLabel("Phone number").fill("+12025550126");
  await button(shopper,"Create order").click();
  await shopper.getByRole("link",{name:"Track progress"}).click();
  await shopper.getByRole("heading",{name:"Order placed", level:1}).waitFor();
  assert.ok(shopper.url().startsWith(shopOrigin + "/track#"));
  await button(shopper,"Cancel this order").click();
  await button(shopper,"Confirm cancellation").click();
  await shopper.getByRole("heading",{name:"Cancelled", level:1}).waitFor();
  await verifyLayout(shopper, "shop-address-track-mobile");
  assert.equal(await shopper.evaluate(() => fetch("/api/v1/auth/login", { method:"POST", headers:{"Content-Type":"application/json","X-Requested-With":"CustomerConnect"},
    body:JSON.stringify({ email:"seller@example.com", password:"not-the-password" }) }).then(r => r.status)), 401);
  for (const [from, to] of [
    [shopOrigin + "/stores/river-loom-studio?q=indigo", shopOrigin + "/?q=indigo"],
    [shopOrigin + "/vendor/login", main + "/vendor/login"],
    [shopOrigin + "/brand-board", main + "/brand-board"],
    [shopOrigin + "/products/" + rivalItem.id, main + "/products/" + rivalItem.id],
    [main.replace("//", "//www.") + "/brand-board", main + "/brand-board"],
  ]) {
    await shopper.goto(from);
    await shopper.waitForURL(to);
  }
  for (const address of ["/", "/brand-board", "/products/" + rivalItem.id, "/stores/" + rival.vendor_slug]) {
    await shopper.goto(main + address);
    for (const width of [320, 360, 390, 430, 540, 600, 768, 960, 1097, 1280, 1536, 1920]) {
      await shopper.setViewportSize({width,height:900});
      await verifyWords(shopper, address + " at " + width);
      assert.ok(await shopper.evaluate(() => document.documentElement.scrollWidth <= innerWidth), address + " overflows at " + width);
    }
    if (process.env.CC_SCREENSHOTS) for (const width of [390, 1920]) {
      await shopper.setViewportSize({width,height:900});
      await shopper.screenshot({ path:path.join(process.env.CC_SCREENSHOTS, "words" + address.replaceAll("/","_") + width + ".png"), fullPage:true });
    }
  }
  await shopper.setViewportSize({width:390,height:844});
  await shopper.goto("http://no-such-shop." + domain);
  await shopper.getByRole("heading",{name:"Page unavailable"}).waitFor();
  for (const site of [origin, main]) {
    await shopper.goto(site + "/stores/river-loom-studio");
    await shopper.getByRole("heading",{name:shop, level:1}).waitFor();
    await shopper.getByRole("link",{name:/Brand Board/}).first().waitFor();
  }
  await button(seller,"Retire " + item).click();
  await button(seller,"Confirm retirement").click();
  await seller.getByText("Product retired.").waitFor();
  await customer.goto(origin + "/?q=indigo");
  await customer.getByRole("heading",{name:"No matching products"}).waitFor();
  assert.deepEqual(errors, []);
});
