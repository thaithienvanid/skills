---
tags: [architect-well]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Should `calculate_shipping_cost` live as a method on `Order` or in a separate `ShippingCalculator` class? Right now shipping is just a flat rate by country.
