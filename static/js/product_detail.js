console.log("PRODUCT DETAIL JS LOADED");


// ===============================
// PRODUCT DETAIL API
// ===============================

document.addEventListener("DOMContentLoaded", function () {

    const productPage = document.querySelector(".product-page");

    if (!productPage) {
        return;
    }

    const slug = productPage.dataset.productSlug;

    if (!slug) {
        return;
    }

    console.log("Product slug:", slug);

    fetch(`/api/products/${slug}/`, {
        method: "GET",
        headers: {
            "Accept": "application/json"
        }
    })
        .then(function (response) {

            if (!response.ok) {
                throw new Error("Failed to load product.");
            }

            return response.json();

        })
        .then(function (product) {

            console.log("Product API received:", product);

            updateProductDetails(product);

        })
        .catch(function (error) {

            console.error(
                "Product Detail API Error:",
                error
            );

        });

});


function updateProductDetails(product) {

    window.productStock = product.stock;

    const stockStatus =
        document.getElementById("productStockStatus");

    const name =
        document.getElementById("productName");

    const shortDescription =
        document.getElementById("productShortDescription");

    const description =
        document.getElementById("productDescription");

    const manufacturer =
        document.getElementById("productManufacturer");

    const category =
        document.getElementById("productCategory");

    const weight =
        document.getElementById("productWeight");

    const sku =
        document.getElementById("productSKU");

    const discountPrice =
        document.getElementById("productDiscountPrice");

    const originalPrice =
        document.getElementById("productOriginalPrice");

    const cartForm =
        document.getElementById("cartForm");

    const ratingStars =
        document.getElementById("productRatingStars");

    const ratingText =
        document.getElementById("productRatingText");

    if (name) {
        name.textContent = product.name;
    }

    if (shortDescription) {
        shortDescription.textContent =
            product.short_description;
    }

    if (description) {
        description.textContent =
            product.description;
    }

    if (manufacturer) {
        manufacturer.textContent =
            product.manufacturer;
    }

    if (category && product.category) {
        category.textContent =
            product.category.name;
    }

    if (weight) {
        weight.textContent =
            `${product.weight} kg`;
    }

    if (sku) {
        sku.textContent =
            product.sku;
    }


    // ===============================
    // PRICE
    // ===============================

    if (discountPrice) {

        if (
            product.discount_price !== null &&
            product.discount_price !== undefined
        ) {

            discountPrice.textContent =
                `₹${product.discount_price}`;

        }

    }

    if (originalPrice) {

        originalPrice.textContent =
            `₹${product.price}`;

    }

    // ===============================
    // STOCK & AVAILABILITY
    // ===============================

    if (stockStatus) {

        if (!product.is_available || product.stock <= 0) {

            stockStatus.textContent = "Out of Stock";

            stockStatus.classList.remove("in-stock");
            stockStatus.classList.add("out-stock");

        } else {

            stockStatus.textContent =
                `In Stock (${product.stock})`;

            stockStatus.classList.remove("out-stock");
            stockStatus.classList.add("in-stock");

        }

    }

    // ===============================
    // CART STOCK LIMIT
    // ===============================

    if (cartForm) {

        if (!product.is_available || product.stock <= 0) {

            cartForm.style.display = "none";

        }

    }

    // ===============================
    // RATING & REVIEWS
    // ===============================

    if (ratingStars && ratingText) {

        const averageRating =
            parseFloat(product.average_rating) || 0;

        const reviewCount =
            parseInt(product.review_count) || 0;

        ratingStars.innerHTML = "";

        for (let i = 1; i <= 5; i++) {

            const star =
                document.createElement("span");

            star.textContent = "★";

            if (i <= Math.round(averageRating)) {
                star.style.color = "#ffc107";
            } else {
                star.style.color = "#d6d6d6";
            }

            ratingStars.appendChild(star);
        }

        if (reviewCount > 0) {

            ratingText.textContent =
                `${averageRating.toFixed(1)}/5 • ${reviewCount} Review${reviewCount !== 1 ? "s" : ""}`;

        } else {

            ratingText.textContent =
                "No Reviews Yet";

        }

    }

}




// ===============================
// QUANTITY
// ===============================

const quantityInput =
    document.getElementById("quantity");


function increaseQuantity() {

    let quantity =
        document.getElementById("quantity");

    let hidden =
        document.getElementById("quantityInput");

    quantity.value =
        parseInt(quantity.value) + 1;

    hidden.value =
        quantity.value;

}


function decreaseQuantity() {

    let quantity =
        document.getElementById("quantity");

    let hidden =
        document.getElementById("quantityInput");

    if (parseInt(quantity.value) > 1) {

        quantity.value =
            parseInt(quantity.value) - 1;

        hidden.value =
            quantity.value;

    }

}


// ===============================
// PRODUCT IMAGE
// ===============================

function changeImage(element) {

    document.getElementById("mainImage").src =
        element.src;

    document.querySelectorAll(".thumb").forEach(img => {

        img.classList.remove("active-thumb");

    });

    element.classList.add("active-thumb");

}


// ===============================
// ADD TO CART
// ===============================

document.addEventListener("DOMContentLoaded", function () {

    const form =
        document.getElementById("cartForm");

    if (!form) {
        return;
    }

    form.addEventListener("submit", function (e) {

        e.preventDefault();

        const quantityInput =
            document.getElementById("quantityInput");

        const quantity =
            parseInt(quantityInput.value);

        if (
            !Number.isInteger(quantity) ||
            quantity < 1
        ) {
            return;
        }

        if (
            !window.productStock ||
            quantity > window.productStock
        ) {

            const toast =
                document.getElementById("toast");

            toast.innerText =
                `Only ${window.productStock} items are available.`;

            toast.classList.add("show");

            setTimeout(() => {

                toast.classList.remove("show");

            }, 3000);

            return;
        }

        fetch(form.dataset.url, {

            method: "POST",

            headers: {

                "X-CSRFToken":
                    document.querySelector(
                        "[name=csrfmiddlewaretoken]"
                    ).value,

            },

            body: new URLSearchParams({

                quantity: quantity

            })

        })

            .then(res => res.json())

            .then(data => {

                if (data.success) {

                    const toast =
                        document.getElementById("toast");

                    toast.innerText =
                        data.message;

                    toast.classList.add("show");

                    setTimeout(() => {

                        toast.classList.remove("show");

                    }, 3000);


                    const cartCounter =
                        document.getElementById("cartCount");

                    if (cartCounter) {

                        cartCounter.innerText =
                            data.cart_count;

                    }

                }

            });

    });

});