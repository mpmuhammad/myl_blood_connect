// Draws the appreciation poster for a blood donation on a canvas, in the browser,
// so names in any script use the fonts on the user's device.
window.myl_blood_connect = window.myl_blood_connect || {};

(function () {
	const WIDTH = 1080;
	const HEIGHT = 1350;
	const RED = "#c81e2b";
	const INK = "#1f1f1f";
	const MUTED = "#5c5c5c";
	const FONT = '"Inter", "Noto Sans Malayalam", system-ui, sans-serif';

	function load_image(src) {
		return new Promise((resolve, reject) => {
			const image = new Image();
			image.onload = () => resolve(image);
			image.onerror = reject;
			image.src = src;
		});
	}

	// Writes centred text, shrinking it until it fits.
	function write(ctx, text, y, size, { weight = 400, color = INK, max = WIDTH - 160 } = {}) {
		do {
			ctx.font = `${weight} ${size}px ${FONT}`;
			size -= 2;
		} while (size > 20 && ctx.measureText(text).width > max);
		ctx.fillStyle = color;
		ctx.fillText(text, WIDTH / 2, y, max);
	}

	function draw_drop(ctx, x, y, height, color) {
		const r = height * 0.32;
		const cy = y + height - r;
		ctx.beginPath();
		ctx.moveTo(x, y);
		ctx.bezierCurveTo(x + r * 0.35, y + height * 0.2, x + r, cy - r * 0.75, x + r, cy);
		ctx.arc(x, cy, r, 0, Math.PI);
		ctx.bezierCurveTo(x - r, cy - r * 0.75, x - r * 0.35, y + height * 0.2, x, y);
		ctx.fillStyle = color;
		ctx.fill();
	}

	function draw_photo(ctx, image, x, y, radius) {
		// Crop to a square, a little above centre, where faces usually are.
		const side = Math.min(image.naturalWidth, image.naturalHeight);
		const sx = (image.naturalWidth - side) / 2;
		const sy = (image.naturalHeight - side) / 3;
		ctx.save();
		ctx.beginPath();
		ctx.arc(x, y, radius, 0, Math.PI * 2);
		ctx.clip();
		ctx.drawImage(image, sx, sy, side, side, x - radius, y - radius, radius * 2, radius * 2);
		ctx.restore();
	}

	window.myl_blood_connect.draw_donation_poster = async function (donation) {
		const photo = donation.photo ? await load_image(donation.photo) : null;

		const canvas = document.createElement("canvas");
		canvas.width = WIDTH;
		canvas.height = HEIGHT;
		const ctx = canvas.getContext("2d");
		ctx.textAlign = "center";
		ctx.textBaseline = "alphabetic";

		ctx.fillStyle = "#ffffff";
		ctx.fillRect(0, 0, WIDTH, HEIGHT);
		ctx.fillStyle = RED;
		ctx.fillRect(0, 0, WIDTH, 470);

		write(ctx, "Thank you for giving blood", 130, 64, { weight: 700, color: "#ffffff" });

		const cx = WIDTH / 2;
		const cy = 470;
		const radius = 250;
		ctx.fillStyle = "#ffffff";
		ctx.beginPath();
		ctx.arc(cx, cy, radius + 14, 0, Math.PI * 2);
		ctx.fill();

		if (photo) {
			draw_photo(ctx, photo, cx, cy, radius);
			ctx.fillStyle = "#ffffff";
			ctx.beginPath();
			ctx.arc(cx + 185, cy + 165, 92, 0, Math.PI * 2);
			ctx.fill();
			ctx.fillStyle = RED;
			ctx.beginPath();
			ctx.arc(cx + 185, cy + 165, 80, 0, Math.PI * 2);
			ctx.fill();
			ctx.font = `700 58px ${FONT}`;
			ctx.fillStyle = "#ffffff";
			ctx.fillText(donation.blood_group, cx + 185, cy + 186);
		} else {
			draw_drop(ctx, cx, cy - 205, 410, RED);
			ctx.font = `700 92px ${FONT}`;
			ctx.fillStyle = "#ffffff";
			ctx.fillText(donation.blood_group, cx, cy + 108);
		}

		write(ctx, donation.name, 850, 76, { weight: 700 });
		if (donation.unit) write(ctx, donation.unit, 912, 38, { color: MUTED });
		write(ctx, `Donated blood on ${donation.date}`, 1000, 42, { weight: 600, color: RED });
		write(ctx, "Your gift of blood can save a life.", 1072, 36);
		write(ctx, "We are grateful to you.", 1122, 36);

		ctx.fillStyle = "#e2e2e2";
		ctx.fillRect(80, 1190, WIDTH - 160, 2);
		write(ctx, "MYL Blood Connect", 1250, 36, { weight: 700 });
		write(ctx, "Muslim Youth League, Thiruvallur Panchayath Committee", 1298, 28, {
			color: MUTED,
		});

		return canvas;
	};
})();
