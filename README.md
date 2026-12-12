# Nae's Collection website

Multi-page shop website for **Nae's Collection**: lingerie, shoes, sneakers, bags, unisex and accessories.
Black and rose-gold brand, with a different accent colour for each department.

## What's in here

| Folder | Contents |
| --- | --- |
| `design/` | The approved page designs, built on the Claude design canvas |
| `photos/` | Placeholder product photos (free stock from Unsplash) and the brand logo |
| `photos/flyer-crops/` | Crops from the original launch flyer |
| `reference/` | The original launch flyer and logo |
| `vendor/` | `three.min.js` (three.js r149, MIT licence), used for the 3D backgrounds |

### Design files

| File | Page | Accent |
| --- | --- | --- |
| `Main.dc.html` | Homepage | Rose gold |
| `Lingerie.dc.html` | Lingerie | Burgundy |
| `Shoes.dc.html` | Shoes | Blush |
| `Sneakers.dc.html` | Sneakers | Violet |
| `Bags.dc.html` | Bags | Champagne |
| `Cart.dc.html` | Shared bag, checkout, card payment and printed receipt | Follows the page |
| `canvas.json` | Layout of the design canvas | |
| `blob-map.json` | Maps each `/_blob/...` image link in the designs to its file in `photos/` or `vendor/` | |

The `.dc.html` files use the Claude design-canvas format (`support.js`, `{{ }}` bindings, `<sc-if>` and `<sc-for>`).
They run inside that canvas and are not plain web pages yet. Images are linked as `/_blob/<id>`; `design/blob-map.json` gives the local file for each one.

## Features in the designs

- Animations: particle logo, 3D parallax, before/after slider, image accordion, liquid-distortion hover, dripping button, exploded product views, spiral gallery, text-character animation, dot-burst page transitions
- Scroll-driven scenes: velvet curtains (Lingerie), drop-room shutter (Sneakers), vault door (Bags)
- Live 3D backgrounds on each category page (three.js)
- Stock on every product: low-stock labels and blurred "Sold out" cards
- Bag remembered across pages, with photos and stock status
- Checkout by card (Paystack-style screen with a live 3D card), bank transfer with proof upload, or WhatsApp
- Receipt that prints from an animated printer
- Order tracking timeline
- Mobile menu and phone layouts

## Still mocked (not real yet)

Payments, stock levels, orders, tracking and the admin site are sample data for now.
Placeholders still to fill in: `[YOUR NUMBER]` (WhatsApp), `[BANK NAME]`, `[ACCOUNT NUMBER]`, `[STORE ADDRESS]`.

## Next

1. Unisex and Accessories pages
2. Admin site (add products, photos, prices and stock, verify payments, update order status)
3. Full build: Next.js, Supabase, Paystack, hosted on Vercel
