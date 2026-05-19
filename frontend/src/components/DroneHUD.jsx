import { motion } from "framer-motion";
import { useEffect, useState } from "react";

import {
  Battery,
  Wifi,
  Radio,
  Gauge,
  MapPinned,
  Shield,
} from "lucide-react";

export default function DroneHUD() {

  const [data, setData] = useState({
    altitude: 0,
    speed: 0,
    battery: 0,
    targets: 0,
    yaw: 0,
  });

  useEffect(() => {
    fetch("http://127.0.0.1:8000/telemetry")
      .then((res) => res.json())
      .then((json) => setData(json))
      .catch((err) => console.log(err));
  }, []);

  return (
    <div className="relative w-full h-screen overflow-hidden bg-black text-green-400">

      {/* DRONE BACKGROUND IMAGE */}
      <img
        src="https://images.unsplash.com/photo-1508614589041-895b88991e3e"
        alt="Drone Background"
        className="absolute w-full h-full object-cover opacity-40"
      />

      {/* LIVE CAMERA FEED */}
      <video
        autoPlay
        muted
        playsInline
        className="absolute w-full h-full object-cover opacity-40 mix-blend-screen"
        ref={(video) => {
          if (video) {
            navigator.mediaDevices
              .getUserMedia({ video: true })
              .then((stream) => {
                video.srcObject = stream;
              });
          }
        }}
      />

      {/* DARK OVERLAY */}
      <div className="absolute inset-0 bg-black/40 backdrop-blur-[1px]" />

      {/* GRID EFFECT */}
      <div className="absolute inset-0 bg-[linear-gradient(rgba(0,255,0,0.06)_1px,transparent_1px),linear-gradient(90deg,rgba(0,255,0,0.06)_1px,transparent_1px)] bg-[size:40px_40px]" />

      {/* SCAN LINE EFFECT */}
      <div className="absolute inset-0 pointer-events-none overflow-hidden">
        <motion.div
          animate={{ y: ["-100%", "100%"] }}
          transition={{
            repeat: Infinity,
            duration: 4,
            ease: "linear",
          }}
          className="absolute w-full h-32 bg-gradient-to-b from-transparent via-green-500/10 to-transparent"
        />
      </div>

      {/* TOP BAR */}
      <div className="absolute top-0 left-0 right-0 flex justify-between p-4">

        <div className="flex gap-4">

          <div className="bg-black/40 border border-green-500 px-4 py-2 rounded-xl flex items-center gap-2 backdrop-blur-md">
            <Battery size={18} />
            {data.battery}%
          </div>

          <div className="bg-black/40 border border-green-500 px-4 py-2 rounded-xl flex items-center gap-2 backdrop-blur-md">
            <Wifi size={18} />
            Connected
          </div>

        </div>

        <div className="bg-black/40 border border-green-500 px-4 py-2 rounded-xl flex items-center gap-2 backdrop-blur-md animate-pulse">
          <Radio size={18} />
          AI TARGET MODE
        </div>
      </div>

      {/* AI ALERT */}
      <motion.div
        animate={{ opacity: [0.4, 1, 0.4] }}
        transition={{
          repeat: Infinity,
          duration: 1.5,
        }}
        className="absolute top-20 right-6 bg-red-500/20 border border-red-500 px-4 py-2 rounded-xl text-red-400"
      >
        ⚠ AI DETECTED MOVEMENT
      </motion.div>

      {/* LEFT PANEL */}
      <div className="absolute left-4 top-24 w-72 space-y-4">

        <div className="bg-black/40 backdrop-blur-md border border-green-500 rounded-2xl p-4 shadow-[0_0_20px_rgba(0,255,0,0.2)]">

          <h2 className="text-xl font-bold mb-4">Telemetry</h2>

          <div className="space-y-3">
            <p>Altitude : {data.altitude}m</p>
            <p>Speed : {data.speed} km/h</p>
            <p>Heading : North-East</p>
            <p>Wind : Stable</p>
          </div>

        </div>

        <div className="bg-black/40 backdrop-blur-md border border-green-500 rounded-2xl p-4 shadow-[0_0_20px_rgba(0,255,0,0.2)]">

          <h2 className="text-xl font-bold mb-4">Mission Status</h2>

          <div className="space-y-3">
            <p>Targets Locked : {data.targets}</p>
            <p>Threat Level : Low</p>
            <p>Signal Strength : Strong</p>
          </div>

        </div>

      </div>

      {/* CENTER TARGET */}
      <div className="absolute inset-0 flex items-center justify-center">

        <motion.div
          animate={{ rotate: 360 }}
          transition={{
            repeat: Infinity,
            duration: 8,
            ease: "linear",
          }}
          className="w-56 h-56 border-2 border-green-400 rounded-full flex items-center justify-center shadow-[0_0_40px_rgba(0,255,0,0.4)]"
        >

          <div className="relative w-24 h-24 border border-red-500">

            {/* CROSSHAIR */}
            <div className="absolute top-1/2 left-0 w-full h-[1px] bg-red-500" />
            <div className="absolute left-1/2 top-0 h-full w-[1px] bg-red-500" />

            {/* RADAR SCANNER */}
            <motion.div
              animate={{ rotate: 360 }}
              transition={{
                repeat: Infinity,
                duration: 3,
                ease: "linear",
              }}
              className="absolute inset-0 origin-center"
            >
              <div className="w-full h-[2px] bg-green-400 absolute top-1/2 left-0 shadow-[0_0_15px_rgba(0,255,0,0.8)]" />
            </motion.div>

          </div>

        </motion.div>

      </div>

      {/* TARGET BOX */}
      <motion.div
        animate={{
          x: [0, 20, -20, 0],
          y: [0, -10, 10, 0],
        }}
        transition={{
          repeat: Infinity,
          duration: 5,
        }}
        className="absolute top-[35%] left-[60%] w-40 h-40 border-2 border-red-500"
      >
        <div className="absolute -top-6 left-0 text-red-400 text-sm">
          TARGET LOCKED
        </div>
      </motion.div>

      {/* CAMERA TIMESTAMP */}
      <div className="absolute bottom-36 left-6 text-green-300 text-sm tracking-widest">
        DRONE CAM • LIVE FEED • 04:32:18 UTC
      </div>

      {/* BOTTOM PANELS */}
      <div className="absolute bottom-4 left-4 right-4 flex justify-between">

        {/* FLIGHT DATA */}
        <div className="bg-black/40 backdrop-blur-md border border-green-500 rounded-2xl p-4 w-72 shadow-[0_0_20px_rgba(0,255,0,0.2)]">

          <div className="flex items-center gap-2 mb-4">
            <Gauge />
            <h2 className="text-lg font-bold">Flight Data</h2>
          </div>

          <div className="space-y-2">
            <p>Pitch : 12°</p>
            <p>Yaw : {data.yaw}°</p>
            <p>Roll : 4°</p>
          </div>

        </div>

        {/* GPS */}
        <div className="bg-black/40 backdrop-blur-md border border-green-500 rounded-2xl p-4 w-72 shadow-[0_0_20px_rgba(0,255,0,0.2)]">

          <div className="flex items-center gap-2 mb-4">
            <MapPinned />
            <h2 className="text-lg font-bold">GPS</h2>
          </div>

          <div className="space-y-2">
            <p>Lat : 28.4595</p>
            <p>Lon : 77.0266</p>
            <p>Status : Active</p>
          </div>

        </div>

        {/* SECURITY */}
        <div className="bg-black/40 backdrop-blur-md border border-green-500 rounded-2xl p-4 w-72 shadow-[0_0_20px_rgba(0,255,0,0.2)]">

          <div className="flex items-center gap-2 mb-4">
            <Shield />
            <h2 className="text-lg font-bold">Security</h2>
          </div>

          <div className="space-y-2">
            <p>Encryption : Enabled</p>
            <p>AI Defense : Active</p>
            <p>Access : Authorized</p>
          </div>

        </div>

      </div>

    </div>
  );
}