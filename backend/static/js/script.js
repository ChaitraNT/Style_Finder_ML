document.addEventListener("DOMContentLoaded", function () {
    console.log("Swift Style Finder Loaded!");

    // Search Button Functionality
    document.getElementById("search-btn").addEventListener("click", function () {
        let query = document.getElementById("search-input").value.trim();
        if (query === "") {
            alert("Please enter a search query!");
            return;
        }
        fetchProducts(query);
    });

    // Voice Search
    document.getElementById("voice-search").addEventListener("click", () => {
        let recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
        recognition.onresult = event => {
            document.getElementById("search-input").value = event.results[0][0].transcript;
            fetchProducts(event.results[0][0].transcript);
        };
        recognition.start();
    });

    // Fetch products from backend API
    function fetchProducts(query) {
        fetch("http://127.0.0.1:5000/optimize", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ search_query: query })
        })
        .then(response => response.json())
        .then(data => {
            displayProducts(data.products);
        })
        .catch(error => {
            console.error("Error fetching products:", error);
        });
    }

    // Function to Display Products
    function displayProducts(products) {
        let productList = document.getElementById("product-list");
        productList.innerHTML = ""; // Clear previous results

        if (products.length === 0) {
            productList.innerHTML = "<p>No matching products found.</p>";
            return;
        }

        products.forEach(product => {
            productList.innerHTML += `
                <div class="product-card">
                    <img src="/${product.image}" alt="${product.name}">
                    <h3>${product.name}</h3>
                    <p>${product.description}</p>
                    <p>Price: $${product.price}</p>
                </div>
            `;
        });
    }
});
