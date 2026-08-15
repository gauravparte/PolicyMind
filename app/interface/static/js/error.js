function validateForm() {
  const query = document.getElementById('query')?.value.trim();
  const examplesBox = document.getElementById('examplesBox');

  if (!query) {
    if (examplesBox) examplesBox.style.display = 'block';
    const validationModal = document.getElementById('validationModal');
    if (validationModal) validationModal.style.display = 'block';
    return false;
  }

  return true;
}

function closeValidationModal() {
  const validationModal = document.getElementById('validationModal');
  if (validationModal) validationModal.style.display = 'none';
}

function closeModal() {
  const modal = document.getElementById('errorModal');
  if (modal) modal.style.display = 'none';
}


function toggleUserDropdown() {
  const dropdown = document.getElementById("userDropdown");
  if (dropdown) {
    dropdown.style.display = dropdown.style.display === "none" ? "block" : "none";
  }
}

document.querySelectorAll('.example').forEach(item => {
  item.addEventListener('click', function () {
    const queryInput = document.getElementById('query');
    if (queryInput) queryInput.value = this.textContent;
  });
});

window.onclick = function (event) {
  const dropdown = document.getElementById("userDropdown");
  if (dropdown && event.target && !event.target.matches('.user-icon')) {
    if (dropdown.style.display === "block") {
      dropdown.style.display = "none";
    }
  }

  const validationModal = document.getElementById("validationModal");
  if (validationModal && event.target === validationModal) {
    validationModal.style.display = "none";
  }
};

