# Web frontend — Folder Spec

## Purpose
Next.js customer/vendor web application. package.json is the Node dependency source of truth.

## Knowledge-transfer rule
Update this file whenever this folder gains or loses a responsibility, a key dependency, or an important operational assumption.

`proxy.ts` limits a shop's own address to that shop, its products and order tracking, and sends other pages to the main domain.
