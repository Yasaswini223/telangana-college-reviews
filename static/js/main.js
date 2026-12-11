/**
 * Telangana Engineering College Review System - Main JS
 */

document.addEventListener("DOMContentLoaded", function () {
    initCollegeSearchAutocomplete();
    initStarRatingSelector();
    initRealtimeSpellcheckPreview();
    initHelpfulVoteHandler();
});

/**
 * Autocomplete College Search Bar
 */
function initCollegeSearchAutocomplete() {
    const searchInput = document.getElementById("collegeSearchInput");
    const dropdown = document.getElementById("autocompleteDropdown");

    if (!searchInput || !dropdown) return;

    let debounceTimer;

    searchInput.addEventListener("input", function () {
        clearTimeout(debounceTimer);
        const query = this.value.trim();

        if (query.length < 1) {
            dropdown.style.display = "none";
            dropdown.innerHTML = "";
            return;
        }

        debounceTimer = setTimeout(() => {
            fetch(`/api/colleges/search?q=${encodeURIComponent(query)}`)
                .then(res => res.json())
                .then(data => {
                    dropdown.innerHTML = "";
                    if (data.length === 0) {
                        dropdown.innerHTML = `<div class="autocomplete-item text-muted">No Telangana colleges found matching "${query}"</div>`;
                    } else {
                        data.forEach(college => {
                            const item = document.createElement("div");
                            item.className = "autocomplete-item d-flex justify-content-between align-items-center";
                            item.innerHTML = `
                                <div>
                                    <strong>${college.name}</strong>
                                    <div class="small text-muted"><i class="fas fa-map-marker-alt me-1"></i>${college.location} | ${college.university}</div>
                                </div>
                                <span class="badge bg-primary rounded-pill">${college.code}</span>
                            `;
                            item.addEventListener("click", function () {
                                window.location.href = `/college/${college.id}`;
                            });
                            dropdown.appendChild(item);
                        });
                    }
                    dropdown.style.display = "block";
                })
                .catch(err => console.error("Error fetching colleges:", err));
        }, 200);
    });

    document.addEventListener("click", function (e) {
        if (!searchInput.contains(e.target) && !dropdown.contains(e.target)) {
            dropdown.style.display = "none";
        }
    });
}

/**
 * Interactive Star Rating Input Handler
 */
function initStarRatingSelector() {
    const starLabels = document.querySelectorAll(".star-input-group label");
    const ratingText = document.getElementById("selectedRatingText");

    if (!starLabels.length || !ratingText) return;

    const descriptions = {
        "1": "1 Star - Poor",
        "2": "2 Stars - Average",
        "3": "3 Stars - Good",
        "4": "4 Stars - Very Good",
        "5": "5 Stars - Excellent"
    };

    const inputs = document.querySelectorAll(".star-input-group input");
    inputs.forEach(input => {
        input.addEventListener("change", function () {
            ratingText.innerText = descriptions[this.value] || "";
        });
    });
}

/**
 * Live Realtime Auto Spellcheck Preview in Write Review Module
 */
function initRealtimeSpellcheckPreview() {
    const rawInput = document.getElementById("rawReviewText");
    const correctedPreview = document.getElementById("correctedReviewPreview");
    const previewContainer = document.getElementById("spellcheckPreviewContainer");

    if (!rawInput || !correctedPreview || !previewContainer) return;

    let typingTimer;

    rawInput.addEventListener("input", function () {
        clearTimeout(typingTimer);
        const text = this.value.trim();

        if (text.length < 5) {
            previewContainer.style.display = "none";
            return;
        }

        typingTimer = setTimeout(() => {
            fetch("/api/preview-correction", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ text: text })
            })
            .then(res => res.json())
            .then(data => {
                if (data.corrected && data.corrected !== text) {
                    correctedPreview.innerText = data.corrected;
                    previewContainer.style.display = "block";
                } else {
                    previewContainer.style.display = "none";
                }
            })
            .catch(err => console.error("Error previewing spellcheck:", err));
        }, 400);
    });
}

/**
 * Helpful Vote Handler
 */
function initHelpfulVoteHandler() {
    document.querySelectorAll(".btn-vote-helpful").forEach(button => {
        button.addEventListener("click", function () {
            const reviewId = this.getAttribute("data-review-id");
            fetch(`/vote-review/${reviewId}`, { method: "POST" })
                .then(res => res.json())
                .then(data => {
                    if (data.success) {
                        const countSpan = this.querySelector(".helpful-count");
                        if (countSpan) countSpan.innerText = data.new_count;
                        this.classList.add("btn-primary");
                        this.classList.remove("btn-outline-secondary");
                    } else {
                        alert(data.message || "Please log in to vote.");
                    }
                })
                .catch(err => console.error("Error voting:", err));
        });
    });
}
