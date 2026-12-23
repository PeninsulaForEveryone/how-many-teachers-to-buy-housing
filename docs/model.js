// The whole calculation. Used by the page and by tests/model.test.mjs.
export function monthlyMortgage(loan, annualRate, years) {
  const n = years * 12, r = annualRate / 12;
  return r === 0 ? loan / n : (loan * r) / (1 - (1 + r) ** -n);
}

export function afford(price, pay, a) {
  if (price == null || pay == null) return null;
  const down = price * a.down;
  const mortgage = monthlyMortgage(price - down, a.rate, a.term_years);
  const monthly = mortgage + (price * a.property_tax + a.insurance) / 12;
  const income = (monthly * 12) / a.share;
  return { down, mortgage, monthly, income, teachers: income / pay, downYears: down / pay };
}

// 1 is the most affordable (fewest teachers). Rows without a value are left out.
export function rank(rows, value) {
  const sorted = rows.filter(r => value(r) != null).sort((a, b) => value(a) - value(b));
  return new Map(sorted.map((r, i) => [r.name, i + 1]));
}
