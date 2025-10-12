// Tiny parallax tilt on hover
(function() {
	const cards = document.querySelectorAll('.card');
	cards.forEach((card) => {
		let rafId = 0;
		card.addEventListener('mousemove', (e) => {
			const rect = card.getBoundingClientRect();
			const x = (e.clientX - rect.left) / rect.width - 0.5;
			const y = (e.clientY - rect.top) / rect.height - 0.5;
			cancelAnimationFrame(rafId);
			rafId = requestAnimationFrame(() => {
				card.style.transform = `rotateX(${(-y * 4).toFixed(2)}deg) rotateY(${(x * 4).toFixed(2)}deg) translateY(-2px)`;
			});
		});
		card.addEventListener('mouseleave', () => {
			card.style.transform = '';
		});
	});
})();

// Smooth scroll for in-page links
(function() {
	document.querySelectorAll('a[href^="#"]').forEach((a) => {
		a.addEventListener('click', (e) => {
			const id = a.getAttribute('href').slice(1);
			const el = document.getElementById(id);
			if (!el) return;
			e.preventDefault();
			el.scrollIntoView({ behavior: 'smooth', block: 'start' });
		});
	});
})();

// Live Preview Functionality
(function() {
	const previewContainer = document.getElementById('live-preview');
	if (!previewContainer) return;

	const form = document.querySelector('.form');
	if (!form) return;

	// Get all form inputs
	const inputs = form.querySelectorAll('input, textarea');
	
	// Update preview function
	function updatePreview() {
		// Add updating animation
		previewContainer.classList.add('preview-updating');
		
		// Remove animation after a short delay
		setTimeout(() => {
			previewContainer.classList.remove('preview-updating');
		}, 300);
		
		const formData = new FormData(form);
		const data = {};
		
		// Collect all form data
		inputs.forEach(input => {
			if (input.type === 'file') {
				data[input.name] = input.files[0] ? URL.createObjectURL(input.files[0]) : '';
			} else {
				data[input.name] = input.value || '';
			}
		});

		// Update preview content
		updatePreviewContent(data);
	}

	function updatePreviewContent(data) {
		// Update name
		const nameEl = previewContainer.querySelector('.preview-name');
		if (nameEl) {
			nameEl.textContent = data.full_name || 'Your Name';
		}

		// Update contact info
		const emailEl = previewContainer.querySelector('.preview-email');
		if (emailEl) {
			emailEl.textContent = data.email || 'your.email@example.com';
		}

		const phoneEl = previewContainer.querySelector('.preview-phone');
		if (phoneEl) {
			phoneEl.textContent = data.phone || '+1 555 123 4567';
		}

		// Update photo
		const photoEl = previewContainer.querySelector('.preview-photo');
		if (photoEl && data.photo) {
			photoEl.src = data.photo;
			photoEl.style.display = 'block';
		} else if (photoEl) {
			photoEl.style.display = 'none';
		}

		// Update skills
		const skillsEl = previewContainer.querySelector('.preview-skills');
		if (skillsEl) {
			skillsEl.textContent = data.skills || 'Your skills will appear here';
		}

		// Update summary
		const summaryEl = previewContainer.querySelector('.preview-summary');
		if (summaryEl) {
			summaryEl.innerHTML = (data.summary || 'Your professional summary will appear here').replace(/\n/g, '<br>');
		}

		// Update education
		const educationEl = previewContainer.querySelector('.preview-education');
		if (educationEl) {
			educationEl.innerHTML = (data.education || 'Your education details will appear here').replace(/\n/g, '<br>');
		}

		// Update experience
		const experienceEl = previewContainer.querySelector('.preview-experience');
		if (experienceEl) {
			experienceEl.innerHTML = (data.experience || 'Your work experience will appear here').replace(/\n/g, '<br>');
		}

		// Update projects
		const projectsEl = previewContainer.querySelector('.preview-projects');
		if (projectsEl) {
			projectsEl.innerHTML = (data.projects || 'Your projects will appear here').replace(/\n/g, '<br>');
		}
	}

	// Add event listeners to all inputs
	inputs.forEach(input => {
		input.addEventListener('input', updatePreview);
		input.addEventListener('change', updatePreview);
	});

	// Initial preview update
	updatePreview();
})();

// Enhanced scroll to preview functionality
(function() {
	const previewLinks = document.querySelectorAll('a[href="#preview"]');
	previewLinks.forEach(link => {
		link.addEventListener('click', (e) => {
			e.preventDefault();
			const previewSection = document.getElementById('preview');
			if (previewSection) {
				previewSection.scrollIntoView({ 
					behavior: 'smooth', 
					block: 'start' 
				});
				
				// Add a subtle highlight effect
				previewSection.style.background = 'rgba(108, 141, 255, 0.1)';
				setTimeout(() => {
					previewSection.style.background = '';
				}, 2000);
			}
		});
	});
})();

