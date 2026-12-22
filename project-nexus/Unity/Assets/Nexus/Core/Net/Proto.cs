namespace Nexus.Net
{
    /// <summary>First byte of a message from the client.</summary>
    public enum Up : byte { None, Input, Login, Look, Rename, Queue, Unqueue, Create, Join, Leave, Ready, Begin, PartyNew, PartyJoin, PartyLeave, Chat, Mute, Report, Friend, Eco, Ask, Forget }

    /// <summary>First byte of a message from the server.</summary>
    public enum Down : byte { None, Snap, Welcome, Denied, Profile, Room, Roster, Scores, Kill, Hit, Hurt, Blast, Say, Result, NoRoom, Queued, Party, Chat, Friends, EcoResult, Auctions, Offers, Note }

    public enum LoginBy : byte { New, Secret, Session }
    public enum Channel : byte { Room, Party, Whisper }
    public enum FriendOp : byte { Ask, Accept, Remove, List, Invite }
    public enum EcoOp : byte { Buy, List, Bid, Cancel, Propose, Accept, Withdraw }
    public enum Want : byte { Profile, Auctions, Offers }

    /// <summary>Settings of a server, from the command line or from the game when it hosts itself.</summary>
    public sealed class ServerConfig
    {
        public int Port = 27960, MaxPeople = 128, KeyBits = 2048, MaxPerHost = 16;
        public string Folder = "data", Name = "Nexus server";
        /// <summary>Only reachable from this computer.</summary>
        public bool Local;
        /// <summary>False for offline practice: no accounts are kept and nothing can be earned.</summary>
        public bool Rewards = true;
        public double LobbySeconds = 10, ResultSeconds = 8, CountdownSeconds = 5, GraceSeconds = 45;
        /// <summary>Shorter matches for tests. 0 keeps the numbers of the mode.</summary>
        public int MatchSeconds, Limit;
    }
}
