fn fibonacci(n: i32) -> i32 {
    if n <= 1 {
        return n;
    }
    let mut a: i32 = 0;
    let mut b: i32 = 1;
    let mut i: i32 = 2;
    while i <= n {
        let temp: i32 = a + b;
        a = b;
        b = temp;
        i += 1;
    }
    b
}

fn calculate_gcd(mut x: i32, mut y: i32) -> i32 {
    while y != 0 {
        let temp: i32 = y;
        y = x % y;
        x = temp;
    }
    x
}

fn main() {
    // Example usage to demonstrate functionality
    let fib_result = fibonacci(10);
    let gcd_result = calculate_gcd(48, 18);
    
    // In a real application, you might return these or use them in logic
    // For this translation, we ensure the functions exist and are callable
    let _ = fib_result;
    let _ = gcd_result;
}