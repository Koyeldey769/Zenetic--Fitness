/*
  Updated JS:
  1. Kept mobile menu logic.
  2. Updated dark mode logic to support two separate toggle buttons:
     - #theme-toggle-btn (Desktop, icon-only)
     - #mobile-theme-toggle-btn (Mobile menu, text + icon)
*/

// js/main.js

// === MOBILE MENU TOGGLE LOGIC ===
function setupMobileMenu() {
    const mobileMenuBtn = document.getElementById('mobile-menu-btn');
    const mobileNav = document.getElementById('mobile-nav');
    const mobileNavClose = document.getElementById('mobile-nav-close');
    const body = document.body; // To prevent background scroll

    // Check if all elements exist
    if (mobileMenuBtn && mobileNav && mobileNavClose) {
        
        // Open the menu
        mobileMenuBtn.addEventListener('click', () => {
            mobileNav.classList.add('active'); // Add .active class
            body.style.overflow = 'hidden'; 
        });

        // Close the menu with the close button
        mobileNavClose.addEventListener('click', () => {
            mobileNav.classList.remove('active'); // Remove .active class
            body.style.overflow = ''; 
        });
        
        // Optional: Close menu when a link inside it is clicked
        mobileNav.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', () => {
                mobileNav.classList.remove('active');
                body.style.overflow = '';
            });
        });
        
        // Optional: Close menu if user clicks outside of it (on the main content)
        // Note: This requires the main content area to have an ID, e.g., id="main"
        const mainContent = document.getElementById('main'); 
        if (mainContent) {
            mainContent.addEventListener('click', (event) => {
                 // Close only if the menu is active and the click wasn't on the menu button
                if (mobileNav.classList.contains('active') && !mobileMenuBtn.contains(event.target)) {
                     mobileNav.classList.remove('active');
                     body.style.overflow = '';
                }
            });
        }

    } else {
        console.error("Mobile menu elements not found. Check IDs: #mobile-menu-btn, #mobile-nav, #mobile-nav-close");
    }
}

// --- Other JS Functions (Theme Toggle, Locomotive Scroll, etc.) ---
// Ensure your other functions like setupThemeToggle() are here too

// --- RUN ALL SETUP FUNCTIONS ON DOCUMENT LOAD ---
document.addEventListener('DOMContentLoaded', () => {
    setupMobileMenu();
    // setupThemeToggle(); // Make sure this is called if you use it
    // Initialize LocomotiveScroll if needed
});
// --- NEW: DARK MODE ICON TOGGLE LOGIC (UPDATED FOR MOBILE BUTTON) ---
const themeToggleButtonDesktop = document.querySelector('#theme-toggle-btn');
const themeToggleButtonMobile = document.querySelector('#mobile-theme-toggle-btn');
const mainHtmlElement = document.documentElement; // Selects the <html> tag

// Define SVG icons
const sunIcon = `
    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
        <path stroke-linecap="round" stroke-linejoin="round" d="M12 3v2.25m6.364.386l-1.591 1.591M21 12h-2.25m-.386 6.364l-1.591-1.591M12 18.75V21m-6.364-.386l1.591-1.591M3 12H.75m.386-6.364l1.591 1.591M12 12a2.25 2.25 0 00-2.25 2.25 2.25 2.25 0 002.25 2.25 2.25 2.25 0 002.25-2.25A2.25 2.25 0 0012 12z" />
    </svg>
`;

const moonIcon = `
    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
        <path stroke-linecap="round" stroke-linejoin="round" d="M21.752 15.002A9.718 9.718 0 0118 15.75 9.75 9.75 0 018.25 6c0-1.33.266-2.597.748-3.752A9.753 9.753 0 003 11.25 9.75 9.75 0 0012.75 21a9.753 9.753 0 009.002-6.002z" />
    </svg>
`;

/**
 * Helper function to update the button's content and icon.
 * @param {HTMLElement} btn - The button element.
 * @param {string} theme - The current theme ('dark' or 'light').
 * @param {string} icon - The SVG icon for the *next* mode (e.g., if theme is 'dark', show sunIcon).
 */
function updateButtonHTML(btn, theme, icon) {
    if (btn.classList.contains('mobile-theme-toggle-btn')) {
        // For mobile, display text + icon
        // The text displays the action, so it's the opposite of the current theme
        const modeText = theme === 'dark' ? 'Toggle Light Mode' : 'Toggle Dark Mode';
        btn.innerHTML = `${modeText} ${icon}`;
    } else {
        // For desktop, just display the icon
        btn.innerHTML = icon;
    }
}


/**
 * Sets the theme for the site and updates both toggle buttons.
 * @param {string} theme - The theme to set ('dark' or 'light').
 */
function setTheme(theme) {
    if (theme === 'dark') {
        mainHtmlElement.setAttribute('data-theme', 'dark');
        localStorage.setItem('theme', 'dark');
    } else {
        mainHtmlElement.setAttribute('data-theme', 'light');
        localStorage.setItem('theme', 'light');
    }

    const icon = theme === 'dark' ? sunIcon : moonIcon; // Switch icon to show the *next* mode

    // Update desktop button
    if (themeToggleButtonDesktop) {
        updateButtonHTML(themeToggleButtonDesktop, theme, icon);
    }
    // Update mobile button
    if (themeToggleButtonMobile) {
        updateButtonHTML(themeToggleButtonMobile, theme, icon);
    }
}

// Check for saved theme on load or use system preference
const currentTheme = localStorage.getItem('theme');
if (currentTheme) {
    setTheme(currentTheme); // Apply saved theme
} else {
    // Check system preference
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    setTheme(prefersDark ? 'dark' : 'light'); // Default to system preference
}


// Function to handle the theme toggling logic
function toggleTheme() {
    const activeTheme = mainHtmlElement.getAttribute('data-theme');
    const newTheme = activeTheme === 'light' ? 'dark' : 'light';
    setTheme(newTheme);
}

// Add click listener to the desktop toggle button
if (themeToggleButtonDesktop) {
    themeToggleButtonDesktop.addEventListener('click', toggleTheme);
}

// Add click listener to the mobile toggle button
if (themeToggleButtonMobile) {
    themeToggleButtonMobile.addEventListener('click', () => {
        toggleTheme();
        // Close the mobile menu for better UX
        if (mobileNav) {
            mobileNav.classList.remove('active');
        }
    });
}
// --- END OF DARK MODE LOGIC ---


// --- ORIGINAL LOCOMOTIVE SCROLL (Unchanged) ---
const scroll = new LocomotiveScroll({
    el: document.querySelector('#main'),
    smooth: true
});
// --- END OF LOCOMOTIVE SCROLL ---


// --- ORIGINAL PAGE 3 FEATURE ANIMATION (Unchanged) ---
function page3FeatureAnimation() {
    var elemC = document.querySelector("#elem-container")
    var fixed = document.querySelector("#fixed-image")
    
    // Check if elements exist before adding listeners
    if (elemC && fixed) {
        elemC.addEventListener("mouseenter", function () {
            fixed.style.display = "block"
        })
        
        elemC.addEventListener("mouseleave", function () {
            fixed.style.display = "none"
        })

        var elems = document.querySelectorAll(".elem")
        elems.forEach(function (e) {
            e.addEventListener("mouseenter", function () {
                var image = e.getAttribute("data-image")
                fixed.style.backgroundImage = `url(${image})`
            })
        })
    }
}


// Wait for the DOM to be fully loaded before running the script
    document.addEventListener("DOMContentLoaded", () => {

        // Get all the filter elements
        const searchInput = document.getElementById('searchInput');
        const categoryFilter = document.getElementById('categoryFilter');
        const mealTypeFilter = document.getElementById('mealTypeFilter');
        const recipeRows = document.querySelectorAll('.recipe-row');
        const allCards = document.querySelectorAll('.recipe-card');

        // This is the function that does all the work
        function filterRecipes() {
            const searchText = searchInput.value.toLowerCase();
            const categoryValue = categoryFilter.value;
            const mealValue = mealTypeFilter.value;

            // If all filters are default, show everything and stop
            if (searchText === '' && categoryValue === 'all' && mealValue === 'all') {
                recipeRows.forEach(row => {
                    row.style.display = 'block'; // Show the row
                    row.querySelector('.no-results').style.display = 'none'; // Hide "no results"
                });
                allCards.forEach(card => card.style.display = 'block'); // Show all cards
                return; // Exit the function
            }

            // Loop through each ROW ("High-Protein", "Quick & Easy")
            recipeRows.forEach(row => {
                let hasVisibleCardInRow = false; // Flag to check if any card in this row is visible
                const cardsInRow = row.querySelectorAll('.recipe-card');
                const noResultsMsg = row.querySelector('.no-results');

                // Loop through each CARD inside the current row
                cardsInRow.forEach(card => {
                    // Get the data from the card's data-attributes
                    const title = card.dataset.title.toLowerCase();
                    const category = card.dataset.category;
                    const meals = card.dataset.meal; // e.g., "lunch,dinner"

                    // Check if the card matches all active filters
                    const titleMatch = title.includes(searchText);
                    const categoryMatch = (categoryValue === 'all') || (category === categoryValue);
                    const mealMatch = (mealValue === 'all') || (meals.includes(mealValue));

                    // Show or hide the card based on the matches
                    if (titleMatch && categoryMatch && mealMatch) {
                        card.style.display = 'block'; // Show the card
                        hasVisibleCardInRow = true; // Mark that this row has a visible card
                    } else {
                        card.style.display = 'none'; // Hide the card
                    }
                });

                // After checking all cards in a row, decide if the whole ROW should be visible
                if (hasVisibleCardInRow) {
                    row.style.display = 'block'; // Show the row
                    noResultsMsg.style.display = 'none'; // Hide "no results"
                } else {
                    // If no cards are visible AND a filter is active, hide the whole row
                    // (But if no filter is active, we might just be showing a "no results" message)
                    if (searchText !== '' || categoryValue !== 'all' || mealValue !== 'all') {
                        row.style.display = 'none'; // Hide the entire row
                    } else {
                        row.style.display = 'block'; // Show the row, but it will be empty
                        noResultsMsg.style.display = 'block'; // Show "no results"
                    }
                }
            });
        }

        // Add event listeners to run the filter function whenever a filter changes
        searchInput.addEventListener('input', filterRecipes);
        categoryFilter.addEventListener('change', filterRecipes);
        mealTypeFilter.addEventListener('change', filterRecipes);
    });


document.addEventListener("DOMContentLoaded", () => {
  const gooey = document.getElementById("gooey");
  const gooey2 = document.getElementById("gooey2");
  let mouseX = 0, mouseY = 0;
  let targetX = 0, targetY = 0;

  document.addEventListener("mousemove", (e) => {
    mouseX = e.clientX;
    mouseY = e.clientY;
  });

  function animate() {
    // Smooth easing motion
    targetX += (mouseX - targetX) * 0.05;
    targetY += (mouseY - targetY) * 0.05;

    const moveX = (targetX / window.innerWidth - 0.5) * 80;
    const moveY = (targetY / window.innerHeight - 0.5) * 80;

    gooey.style.transform = `translate(calc(-50% + ${moveX}px), calc(-50% + ${moveY}px))`;
    gooey2.style.transform = `translate(calc(-50% + ${moveX / 2}px), calc(-50% + ${moveY / 2}px))`;

    requestAnimationFrame(animate);
  }

  animate();
});


  // Auto update date and weekday
  const dateEl = document.querySelector(".mock-date");
  const monthEl = document.querySelector(".mock-month");
  const weekdayEl = document.querySelector(".mock-weekday");

  const now = new Date();
  const day = now.getDate();
  const month = now.toLocaleString('default', { month: 'short' }).toUpperCase();
  const weekday = now.toLocaleString('default', { weekday: 'long' });

  if (dateEl) dateEl.textContent = day;
  if (monthEl) monthEl.textContent = month;
  if (weekdayEl) weekdayEl.textContent = weekday;



document.addEventListener("DOMContentLoaded", () => {
  const heroImg = document.querySelector("#hero-image");
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        heroImg.classList.add("visible");
        observer.unobserve(heroImg);
      }
    });
  }, { threshold: 0.3 }); // triggers when 30% visible
  observer.observe(heroImg);
});




 // === PROFILE EDIT ===
  const editLink = document.querySelector('.edit-profile-link');
  const profileCard = document.querySelector('.profile-card');

  editLink.addEventListener('click', (e) => {
    e.preventDefault();
    let form = profileCard.querySelector('.profile-edit-form');
    if (!form) {
      form = document.createElement('div');
      form.className = 'profile-edit-form';
      form.innerHTML = `
        <input type="text" id="edit-name" placeholder="Your Name" value="{{ user_profile.name if user_profile else '' }}">
        <input type="number" id="edit-age" placeholder="Age" value="{{ user_profile.age if user_profile else '' }}">
        <select id="edit-gender">
          <option value="">Select Gender</option>
          <option value="Male" {% if user_profile.gender == 'Male' %}selected{% endif %}>Male</option>
          <option value="Female" {% if user_profile.gender == 'Female' %}selected{% endif %}>Female</option>
          <option value="Other" {% if user_profile.gender == 'Other' %}selected{% endif %}>Other</option>
        </select>
        <button class="save-profile-btn">Save Profile</button>
      `;
      profileCard.appendChild(form);
    }
    form.style.display = form.style.display === 'none' ? 'flex' : 'none';
  });

  // === SAVE PROFILE ===
  document.addEventListener('click', async (e) => {
    if (e.target.classList.contains('save-profile-btn')) {
      const name = document.getElementById('edit-name').value;
      const age = document.getElementById('edit-age').value;
      const gender = document.getElementById('edit-gender').value;

      const response = await fetch('/update_profile', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, age, gender })
      });

      const data = await response.json();
      if (data.status === 'success') {
        alert('✅ Profile updated successfully!');
        location.reload(); // Refresh to show new data
      } else {
        alert('⚠️ Error updating profile.');
      }
    }
  });
// Initialize page 3 feature animation