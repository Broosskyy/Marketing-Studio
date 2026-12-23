namespace Nexus
{
    /// <summary>What the simulation of a body needs. Metres, seconds. The defaults are Juno on foot in 0.2.4.</summary>
    public sealed class MoveDef
    {
        public float Run = 5.2f, Sprint = 8.6f, Crouch = 2.4f, Aim = 3.4f;
        public float Jump = 7.8f, AirJump = 7.2f, AirSpeed = 5.5f, Gravity = 24;
        /// <summary>Speed at the start of a slide.</summary>
        public float Slide = 11;

        /// <summary>Any powered suit in 0.2.4.</summary>
        public static MoveDef Suit() => new MoveDef { Run = 6.6f, Sprint = 12.5f, Jump = 11.2f, AirJump = 10.5f, AirSpeed = 9, Slide = 16 };
    }
}
