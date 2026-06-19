import * as THREE from "https://cdn.jsdelivr.net/npm/three@0.158/build/three.module.js";

/* ---------- BASIC ---------- */
const canvas = document.getElementById("tarot-canvas");
const scene = new THREE.Scene();

const camera = new THREE.PerspectiveCamera(
  55,
  window.innerWidth / window.innerHeight,
  0.1,
  100
);
camera.position.z = 6;

const renderer = new THREE.WebGLRenderer({
  canvas,
  alpha: true,
  antialias: true
});
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(window.devicePixelRatio);

/* ---------- LIGHT ---------- */
scene.add(new THREE.AmbientLight(0xffffff, 0.8));
const dirLight = new THREE.DirectionalLight(0xffffff, 1.2);
dirLight.position.set(2, 4, 5);
scene.add(dirLight);

/* ---------- CARD ---------- */
const frontTexture = new THREE.TextureLoader().load("/static/cards/00-TheFool.webp");
frontTexture.encoding = THREE.sRGBEncoding;

const backTexture = new THREE.TextureLoader().load("/static/cards/CardBacks.webp");
backTexture.encoding = THREE.sRGBEncoding;

const frontMaterial = new THREE.MeshStandardMaterial({
  map: frontTexture,
  transparent: true,
  metalness: 0,
  roughness: 1
});

const backMaterial = new THREE.MeshStandardMaterial({
  map: backTexture,
  transparent: true,
  metalness: 0,
  roughness: 1
});

const frontPlane = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 3.6), frontMaterial);
const backPlane = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 3.6), backMaterial);

backPlane.rotation.y = Math.PI;

const card = new THREE.Group();
card.add(frontPlane);
card.add(backPlane);
scene.add(card);

card.position.set(0, 5, 0);
card.rotation.y = 3;

/* ---------- CARD POINTS ---------- */
const cardPoints = [
  { x: 3.2, y: 0, rotY: 3 },
  { x: -3, y: 0, rotY: 0 },
  { x: 3, y: 0, rotY: -0.9 },
  { x: -3, y: 0, rotY: 0.5 },
  { x: 3, y: 0, rotY: -0.9 },
  { x: 3, y: 7, rotY: -0.9 }
];

/* ---------- SECTIONS ---------- */
const sections = [
  document.querySelector("#hero"),
  document.querySelector('[data-card-point="1"]'),
  document.querySelector('[data-card-point="2"]'),
  document.querySelector('[data-card-point="3"]'),
  document.querySelector('[data-card-point="4"]'),
  document.querySelector('[data-card-point="5"]')
];

/* ---------- SCROLL LOGIC ---------- */
const SPEED = 0.08;
let targetX = cardPoints[0].x;
let targetY = cardPoints[0].y;
let targetRotY = cardPoints[0].rotY;

window.addEventListener("scroll", () => {
  const scrollY = window.scrollY;

  // Знаходимо, в якій секції знаходимось
  let currentSection = 0;
  
  for (let i = 0; i < sections.length; i++) {
    if (scrollY >= sections[i].offsetTop) {
      currentSection = i;
    }
  }

  // Обмежуємо максимальну секцію останньою з cardPoints
  currentSection = Math.min(currentSection, cardPoints.length - 1);

  // Якщо ми на останній точці - зупиняємось
  if (currentSection === cardPoints.length - 1) {
    targetX = cardPoints[currentSection].x;
    targetY = cardPoints[currentSection].y;
    targetRotY = cardPoints[currentSection].rotY;
    return;
  }

  // Обробляємо переходи між секціями
  const currTop = sections[currentSection].offsetTop;
  const nextTop = sections[currentSection + 1].offsetTop;
  const progress = (scrollY - currTop) / (nextTop - currTop);

  targetX = THREE.MathUtils.lerp(cardPoints[currentSection].x, cardPoints[currentSection + 1].x, progress);
  targetY = THREE.MathUtils.lerp(cardPoints[currentSection].y, cardPoints[currentSection + 1].y, progress);
  targetRotY = THREE.MathUtils.lerp(cardPoints[currentSection].rotY, cardPoints[currentSection + 1].rotY, progress);
});
/* ---------- ANIMATION ---------- */
function animate() {
  requestAnimationFrame(animate);

  card.position.x += (targetX - card.position.x) * SPEED;
  card.position.y += (targetY - card.position.y) * SPEED;
  card.rotation.y += (targetRotY - card.rotation.y) * SPEED;

  card.rotation.x = Math.sin(Date.now() * 0.001) * 0.04;

  renderer.render(scene, camera);
}
animate();

/* ---------- RESIZE ---------- */
window.addEventListener("resize", () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
