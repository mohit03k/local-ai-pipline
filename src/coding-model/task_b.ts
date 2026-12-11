interface CartItem {
  name: string;
  price: number;
  quantity: number;
}

function calculateTotal(items: CartItem[], taxRate: number, discountCode?: string): number {
  let subtotal = 0;

  for (const item of items) {
    subtotal += item.price * item.quantity;
  }

  if (discountCode === "SAVE20") {
    subtotal = subtotal - 20;
  }

  return subtotal + subtotal * taxRate;
}

// Example usage:
const cart: CartItem[] = [
  { name: "USB Cable", price: 10, quantity: 1 }
];

console.log(calculateTotal(cart, 0.1, "SAVE20")); // Expected: 0, Actual: -11

