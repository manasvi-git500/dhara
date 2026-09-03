document.addEventListener("DOMContentLoaded", function () {

    const shopGrid = document.querySelector(".shop-grid");
    const filterForm = document.querySelector(".shop-filters");
    const shopResults = document.querySelector(".shop-results");

    if (!shopGrid || !filterForm) {
        return;
    }


    // =====================================================
    // GET CSRF TOKEN
    // =====================================================

    function getCookie(name) {

        let cookieValue = null;

        if (document.cookie && document.cookie !== "") {

            const cookies = document.cookie.split(";");

            for (let cookie of cookies) {

                cookie = cookie.trim();

                if (cookie.startsWith(name + "=")) {

                    cookieValue = decodeURIComponent(
                        cookie.substring(name.length + 1)
                    );

                    break;
                }
            }
        }

        return cookieValue;
    }


    // =====================================================
    // ESCAPE HTML
    // =====================================================

    function escapeHTML(value) {

        if (value === null || value === undefined) {
            return "";
        }

        return String(value)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }


    // =====================================================
    // RENDER PRODUCTS
    // =====================================================

    function renderProducts(products) {

        shopGrid.innerHTML = "";

        if (!products || products.length === 0) {

            shopGrid.innerHTML = `

                <div class="empty-products">

                    <h2>No Products Found</h2>

                    <p>
                        Try changing your search or filters.
                    </p>

                </div>

            `;

            updateResults(0);

            return;
        }


        products.forEach(function (product) {

            const name =
                escapeHTML(product.name);

            const description =
                escapeHTML(product.short_description);

            const slug =
                escapeHTML(product.slug);

            const category =
                product.category
                    ? escapeHTML(product.category.name)
                    : "";


            // ---------------------------------------------
            // IMAGE
            // ---------------------------------------------

            let imageHTML = `

                <div class="placeholder">
                    Placeholder
                </div>

            `;


            if (product.image) {

                imageHTML = `

                    <img
                        src="${product.image}"
                        alt="${name}"
                    >

                `;

            }


            // ---------------------------------------------
            // PRICE
            // ---------------------------------------------

            let priceHTML = "";


            if (
                product.discount_price !== null &&
                product.discount_price !== undefined &&
                product.discount_price !== ""
            ) {

                priceHTML = `

                    <span class="discount-price">

                        ₹${escapeHTML(
                            product.discount_price
                        )}

                    </span>

                    <span class="original-price">

                        ₹${escapeHTML(
                            product.price
                        )}

                    </span>

                `;

            } else {

                priceHTML = `

                    <span class="discount-price">

                        ₹${escapeHTML(
                            product.price
                        )}

                    </span>

                `;

            }


            // ---------------------------------------------
            // PRODUCT CARD
            // ---------------------------------------------

            shopGrid.innerHTML += `

                <div class="shop-card">

                    <a href="/shop/${slug}/">

                        <div class="shop-image">

                            ${imageHTML}

                        </div>

                    </a>


                    <div class="shop-card-body">

                        <span class="shop-category">

                            ${category}

                        </span>


                        <h3>

                            ${name}

                        </h3>


                        <p>

                            ${description}

                        </p>


                        <div class="shop-price">

                            ${priceHTML}

                        </div>


                        <a
                            href="/shop/${slug}/"
                            class="btn btn-primary"
                        >

                            View Product

                        </a>

                    </div>

                </div>

            `;

        });


        updateResults(products.length);

    }


    // =====================================================
    // UPDATE RESULT COUNT
    // =====================================================

    function updateResults(count) {

        if (!shopResults) {
            return;
        }


        shopResults.innerHTML = `

            <h3>

                Showing
                ${count}
                Product${count === 1 ? "" : "s"}

            </h3>

        `;

    }


    // =====================================================
    // LOAD PRODUCTS FROM API
    // =====================================================

    function loadProducts() {

        const formData =
            new FormData(filterForm);


        const params =
            new URLSearchParams();


        const search =
            formData.get("search");

        const category =
            formData.get("category");

        const minPrice =
            formData.get("min_price");

        const maxPrice =
            formData.get("max_price");

        const sort =
            formData.get("sort");


        if (search) {

            params.append(
                "search",
                search
            );

        }


        if (category) {

            params.append(
                "category",
                category
            );

        }


        if (minPrice) {

            params.append(
                "min_price",
                minPrice
            );

        }


        if (maxPrice) {

            params.append(
                "max_price",
                maxPrice
            );

        }


        if (sort) {

            params.append(
                "sort",
                sort
            );

        }


        // ---------------------------------------------
        // API REQUEST
        // ---------------------------------------------

        fetch(
            `/api/products/?${params.toString()}`,
            {
                method: "GET",

                headers: {
                    "Accept": "application/json"
                }
            }
        )

        .then(function (response) {

            if (!response.ok) {

                throw new Error(
                    "Unable to load products."
                );

            }

            return response.json();

        })

        .then(function (data) {

            /*
             * Your API currently returns:
             *
             * [
             *     {...},
             *     {...}
             * ]
             *
             * So data itself is the product list.
             */

            renderProducts(data);

        })

        .catch(function (error) {

            console.error(
                "Products API Error:",
                error
            );


            shopGrid.innerHTML = `

                <div class="empty-products">

                    <h2>
                        Unable to Load Products
                    </h2>

                    <p>
                        Please try again later.
                    </p>

                </div>

            `;

        });

    }


    // =====================================================
    // FILTER FORM
    // =====================================================

    filterForm.addEventListener(
        "submit",
        function (event) {

            event.preventDefault();

            loadProducts();

        }
    );


    // =====================================================
    // INITIAL LOAD
    // =====================================================

    loadProducts();

});
