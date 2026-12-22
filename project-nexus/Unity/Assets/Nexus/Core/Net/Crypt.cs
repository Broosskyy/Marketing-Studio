using System;
using System.Security.Cryptography;
using System.Text;

namespace Nexus.Net
{
    /// <summary>Encrypts and authenticates the packets of one connection: AES-128 in counter mode, HMAC-SHA256 cut to 8 bytes, separate keys per direction.</summary>
    public sealed class Crypt : IDisposable
    {
        public const int Tag = 8;
        const int Blocks = 96;
        readonly Aes aesOut, aesIn;
        readonly ICryptoTransform padOut, padIn;
        readonly HMACSHA256 macOut, macIn;
        readonly byte[] counter = new byte[Blocks*16], stream = new byte[Blocks*16], hash = new byte[32];

        public Crypt(byte[] secret, byte[] salt, bool server)
        {
            byte[] down = Derive(secret, salt, "down"), up = Derive(secret, salt, "up");
            byte[] downMac = Derive(secret, salt, "down mac"), upMac = Derive(secret, salt, "up mac");
            aesOut = Block(server ? down : up);
            aesIn = Block(server ? up : down);
            padOut = aesOut.CreateEncryptor();
            padIn = aesIn.CreateEncryptor();
            macOut = new HMACSHA256(server ? downMac : upMac);
            macIn = new HMACSHA256(server ? upMac : downMac);
        }

        static Aes Block(byte[] key)
        {
            var a = Aes.Create();
            a.Mode = CipherMode.ECB;
            a.Padding = PaddingMode.None;
            a.KeySize = 128;
            var k = new byte[16];
            Buffer.BlockCopy(key, 0, k, 0, 16);
            a.Key = k;
            return a;
        }

        static byte[] Derive(byte[] secret, byte[] salt, string label)
        {
            byte[] l = Encoding.ASCII.GetBytes(label);
            var m = new byte[salt.Length+l.Length];
            Buffer.BlockCopy(salt, 0, m, 0, salt.Length);
            Buffer.BlockCopy(l, 0, m, salt.Length, l.Length);
            using (var h = new HMACSHA256(secret)) return h.ComputeHash(m);
        }

        void Mix(ICryptoTransform pad, byte[] data, int offset, int count, uint seq)
        {
            int n = (count+15)/16;
            for (int i = 0; i < n; i++)
            {
                int o = i*16;
                counter[o] = (byte)seq;
                counter[o+1] = (byte)(seq >> 8);
                counter[o+2] = (byte)(seq >> 16);
                counter[o+3] = (byte)(seq >> 24);
                counter[o+4] = (byte)i;
            }
            if (n > 0) pad.TransformBlock(counter, 0, n*16, stream, 0);
            for (int i = 0; i < count; i++) data[offset+i] ^= stream[i];
        }

        /// <summary>Encrypts the body in place and appends the tag. Returns the full length.</summary>
        public int Seal(byte[] data, int head, int total, uint seq)
        {
            Mix(padOut, data, head, total-head, seq);
            macOut.TryComputeHash(new ReadOnlySpan<byte>(data, 0, total), hash, out _);
            Buffer.BlockCopy(hash, 0, data, total, Tag);
            return total+Tag;
        }

        /// <summary>Checks the tag and decrypts in place. Returns the length without the tag, or -1 when the packet is not genuine.</summary>
        public int Open(byte[] data, int head, int length, uint seq)
        {
            int total = length-Tag;
            if (total < head) return -1;
            macIn.TryComputeHash(new ReadOnlySpan<byte>(data, 0, total), hash, out _);
            int diff = 0;
            for (int i = 0; i < Tag; i++) diff |= hash[i]^data[total+i];
            if (diff != 0) return -1;
            Mix(padIn, data, head, total-head, seq);
            return total;
        }

        public void Dispose()
        {
            padOut.Dispose();
            padIn.Dispose();
            aesOut.Dispose();
            aesIn.Dispose();
            macOut.Dispose();
            macIn.Dispose();
        }

        // ---- small helpers
        static readonly RandomNumberGenerator random = RandomNumberGenerator.Create();

        public static byte[] Random(int n)
        {
            var b = new byte[n];
            lock (random) random.GetBytes(b);
            return b;
        }

        public static byte[] Hash(byte[] b)
        {
            using (var h = SHA256.Create()) return h.ComputeHash(b);
        }

        public static string Hex(byte[] b)
        {
            var s = new StringBuilder(b.Length*2);
            foreach (byte x in b) s.Append(x.ToString("x2"));
            return s.ToString();
        }

        public static byte[] FromHex(string s)
        {
            if (s == null || s.Length%2 != 0) return null;
            var b = new byte[s.Length/2];
            for (int i = 0; i < b.Length; i++)
                if (!byte.TryParse(s.Substring(i*2, 2), System.Globalization.NumberStyles.HexNumber, System.Globalization.CultureInfo.InvariantCulture, out b[i])) return null;
            return b;
        }

        public static bool Same(byte[] a, byte[] b)
        {
            if (a == null || b == null || a.Length != b.Length) return false;
            int d = 0;
            for (int i = 0; i < a.Length; i++) d |= a[i]^b[i];
            return d == 0;
        }

        /// <summary>Readable code without letters that look alike.</summary>
        public static string Code(int length)
        {
            const string set = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
            var b = Random(length);
            var c = new char[length];
            for (int i = 0; i < length; i++) c[i] = set[b[i]&31];
            return new string(c);
        }
    }

    /// <summary>The long-term key of a server. Clients remember its fingerprint and refuse a server that suddenly has another one.</summary>
    public sealed class ServerKey : IDisposable
    {
        readonly RSA rsa;
        public readonly byte[] Modulus, Exponent;

        ServerKey(RSA r)
        {
            rsa = r;
            var p = r.ExportParameters(false);
            Modulus = p.Modulus;
            Exponent = p.Exponent;
        }

        public static ServerKey Make(int bits = 2048)
        {
            var r = RSA.Create();
            r.KeySize = bits;
            return new ServerKey(r);
        }

        /// <summary>Loads the key from a file and creates the file on the first start.</summary>
        public static ServerKey Load(string file, int bits = 2048)
        {
            if (System.IO.File.Exists(file))
            {
                var p = new RSAParameters();
                string[] l = System.IO.File.ReadAllText(file).Trim().Split('\n');
                p.Modulus = Convert.FromBase64String(l[0]);
                p.Exponent = Convert.FromBase64String(l[1]);
                p.D = Convert.FromBase64String(l[2]);
                p.P = Convert.FromBase64String(l[3]);
                p.Q = Convert.FromBase64String(l[4]);
                p.DP = Convert.FromBase64String(l[5]);
                p.DQ = Convert.FromBase64String(l[6]);
                p.InverseQ = Convert.FromBase64String(l[7]);
                var r = RSA.Create();
                r.ImportParameters(p);
                return new ServerKey(r);
            }
            var k = Make(bits);
            var q = k.rsa.ExportParameters(true);
            var s = new StringBuilder();
            foreach (var b in new[] { q.Modulus, q.Exponent, q.D, q.P, q.Q, q.DP, q.DQ, q.InverseQ }) s.Append(Convert.ToBase64String(b)).Append('\n');
            System.IO.File.WriteAllText(file, s.ToString());
            return k;
        }

        public byte[] Decrypt(byte[] b)
        {
            try
            {
                return rsa.Decrypt(b, RSAEncryptionPadding.OaepSHA1);
            }
            catch (CryptographicException)
            {
                return null;
            }
        }

        public static byte[] Encrypt(byte[] modulus, byte[] exponent, byte[] secret)
        {
            using (var r = RSA.Create())
            {
                r.ImportParameters(new RSAParameters { Modulus = modulus, Exponent = exponent });
                return r.Encrypt(secret, RSAEncryptionPadding.OaepSHA1);
            }
        }

        public static string Print(byte[] modulus) => Crypt.Hex(Crypt.Hash(modulus)).Substring(0, 32);
        public string Fingerprint => Print(Modulus);
        public void Dispose() => rsa.Dispose();
    }
}
