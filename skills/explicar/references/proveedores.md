# Supplier due diligence

Mandatory before any supplier appears on a purchase page. Added in 1.5 after a recommended store turned out to be one of ~76 clone stores (2026-12-05). Written for buying from Mexico; adjust the local registries (SAT, Profeco) for another country.

**Rule:** a supplier goes on the list only if it passes **all** filters F1–F7 and has **no** alert A1–A12. Missing data means the filter does not pass ("por confirmar"); never assume. Only the user can grant an exception to a filter, and it is recorded in `proveedores[].excepcion`.

If the project keeps a shared registry (e.g. `ecosistema/proveedores.csv`), read it first and reuse reviews younger than 90 days; write new reviews back to it.

## Filters

| # | Filter | Passes when | How to check |
|---|---|---|---|
| F1 | Identity | Own store: legal name and tax id published and valid, real address, domain ≥ 2 years without a change of business. Marketplace: seller profile with history (F4). | WHOIS/RDAP (`whois -h whois.mx`), crt.sh first certificate, Wayback, SAT RFC check, maps. |
| F2 | Protected payment | Credit card, PayPal, Mercado Pago or the marketplace checkout (Amazon A-to-Z, ML Compra Protegida, eBay Money Back). | Gateways really offered at checkout (WooCommerce: `GET /wp-json/wc/store/v1/cart` → `payment_methods`). Always credit card. |
| F3 | Returns | Written by the platform or in the listing (never chat promises): new ≥ 30 days, used ≥ 14 days, covering "does not work / not as described". "No returns" fails. | Policy page or listing; dated capture. On Mercado Libre the window is the one on the listing. |
| F4 | Reputation | eBay ≥ 98 % and ≥ 100 ratings in 12 months, account ≥ 2 years. ML green thermometer and ≥ 100 sales or MercadoLíder. Amazon third party ≥ 90 % and ≥ 100 ratings. Own store ≥ 4.2 with ≥ 50 external reviews and no fraud complaints. | Seller profile; search "<store> fraude", "<store> opiniones", the phone number in quotes. |
| F5 | Exact product | Exact part number, declared condition, real photos of the unit when used, stock consistent with the seller's size. | Listing; ask for a photo with nickname and date for used items over ~$5,000. |
| F6 | Price in band | −25 % to +30 % of the median of 3+ trustworthy sellers **in the same condition and comparable channel** (local vs local, import vs import), landed price. Below −25 % needs a verifiable reason; below −40 % fails. | Comparison table in the review. |
| F7 | Warranty and total cost | New: manufacturer warranty valid in the country or seller ≥ 90 days. Used: optional if F3 passes. Refurbished: ≥ 90 days. Landed cost visible before paying. | Listing, checkout without paying, manufacturer policy (some brands void warranty outside official channels). |

## Alerts (any one discards)

A1 transfer/deposit/crypto/WhatsApp-only payment or a discount for paying outside the platform · A2 external "payment verification portal" · A3 the same phone, address or text on stores of unrelated businesses (reverse IP: `api.hackertarget.com/reverseiplookup`) · A4 domain under 12 months claiming years in business · A5 mass catalogue created in hours or thousands of unrelated products · A6 template reviews · A7 privacy notice without an identified responsible party · A8 new or low-sales account offering several units of an expensive item · A9 catalogue photos on a used item and refusal to send real ones · A10 obsolete phone formats or area codes that do not match the address · A11 price frozen for 6+ months on an unmaintained site · A12 terms that allow cancelling after charging or holding payment "pending stock".

## Record in compra.json

```json
{"nombre": "Core 4 Solutions", "alias": ["Core 4 Solutions (eBay, Eden Prairie MN)"], "sitio": "https://…", "para": "CPU",
 "veredicto": "aprobado-con-condiciones",
 "filtros": {"F1": "pasa", "F2": "pasa", "F3": "pasa", "F4": "pasa", "F5": "por confirmar", "F6": "pasa", "F7": "por confirmar"},
 "alertas": "", "evidencia": "Since 2012; 99.9 %, 22,302 ratings; 30-day returns", "condiciones": "Confirm no PSB lock and real photo",
 "excepcion": "", "fuente": "https://…", "fuente_nombre": "eBay", "revisado": "2026-12-05"}
```

`veredicto` ∈ aprobado, aprobado-con-condiciones, riesgo, evitar, fraude (older confiable / riesgo-medio / riesgo-alto still render). `alias` lets an item's `proveedor` text match the review.

`compra.py revisar` enforces it: an item from a supplier marked `evitar`/`fraude`, with any alert, or with a filter at `no` and no `excepcion` is an **error**; an item ready to pay from a supplier nobody reviewed, or with filters still "por confirmar", is a warning.

## Process

1. Before proposing: at least 3 candidates per item, a record for each; propose only approved ones, keep the rest with the reason.
2. Before paying: revalidate price, stock and return policy the same day.
3. Paying: credit card inside the platform; never share ID documents or receipts outside checkout.
4. Receiving: record the unboxing, photograph labels and serials, run the acceptance tests inside the return window (buy what fails silently last, once the rest is proven).
5. After: note how it went (delivery, condition, service) in the registry.

The agent researches and drafts; the user sends messages and pays.
