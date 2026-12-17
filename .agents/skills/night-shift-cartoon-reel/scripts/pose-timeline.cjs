/* Sample GSAP timelines at exact video-frame positions without a browser. */
const fs = require("node:fs");
const { gsap } = require("gsap");

function sampleTrack(track, positions) {
  const pose = { x: 0, y: 0, angle: 0 };
  const timeline = gsap.timeline({ paused: true });
  let lastTime = 0;
  for (const [time, x, y, angle] of track.poses) {
    if (!Number.isFinite(time) || time <= lastTime || time > 1) {
      throw new Error("Pose times must increase after zero and finish at or before one.");
    }
    timeline.to(pose, { x, y, angle, ease: "sine.inOut", duration: time - lastTime }, lastTime);
    lastTime = time;
  }
  const frames = positions.map((position) => {
    timeline.time(Math.min(lastTime, position), true);
    return [pose.x, pose.y, pose.angle];
  });
  timeline.kill();
  return frames;
}

const request = JSON.parse(fs.readFileSync(0, "utf8"));
const result = request.map(({ tracks, positions }) =>
  tracks.map((track) => sampleTrack(track, positions))
);
gsap.ticker.sleep();
process.stdout.write(JSON.stringify(result));
