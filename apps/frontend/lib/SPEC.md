# Frontend shared library — Folder Spec

## Purpose
Typed API client and shared frontend contracts. Avoid route-specific presentation code.

## Knowledge-transfer rule
Update this file whenever this folder gains or loses a responsibility, a key dependency, or an important operational assumption.

`orders.ts` remembers tracking links in this browser and parses pasted links.

`photo.ts` shrinks a product photo in the browser to the size the API stores.

`shop.ts` recognises a shop's own address from the host name and gives pages the current shop.
