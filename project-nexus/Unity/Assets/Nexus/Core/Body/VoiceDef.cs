namespace Nexus
{
    /// <summary>
    /// How a body sounds when it moves: steps, armour, landing. The ground gives the first layer of a step (see Footing), the body adds its own on top:
    /// cloth for Juno, a fine servo for HALCYON, plates and a deep blow for BASALT. Names are sounds in Resources/Audio, null leaves a layer out.
    /// </summary>
    public sealed class VoiceDef
    {
        /// <summary>Layer of the body in every step, its loudness and pitch.</summary>
        public string Step;
        public float StepVolume = .3f, StepPitch = 1;
        /// <summary>Loudness and pitch of the ground under this body. Heavy bodies press more and lower sound out of the same floor.</summary>
        public float Ground = 1, GroundPitch = 1;
        /// <summary>What rustles or clanks when the body bends, turns or raises an arm.</summary>
        public string Rustle = "cloth";
        public float RustleVolume = .3f;
        /// <summary>Joints with a motor: played when a limb moves far. Null for a body without.</summary>
        public string Servo;
        public float ServoPitch = 1;
        /// <summary>Landing: body layer, and the fall speed in m/s from which it counts as heavy.</summary>
        public string Land, LandHeavy = "land_heavy";
        public float LandHard = 13, LandPitch = 1;
        /// <summary>Sliding along the ground.</summary>
        public string Slide = "slide_cloth";
        /// <summary>Dash or dodge.</summary>
        public string Dash = "dash";
        public float DashPitch = 1;
        /// <summary>Short breath of effort, null for bodies that hide it.</summary>
        public string Effort;
    }
}
