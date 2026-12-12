// SPDX-License-Identifier: GPL-2.0-or-later
// sds-android-unlock: unlocks every character in a save of The Seven Deadly Sins: Knights of Britannia (v01.03).
// The save is a BinaryFormatter SaveFile {md5_hash, savedata}; the game checks MD5(serialized savedata, the whole
// MemoryStream buffer). The desktop's Mono writes BinaryFormatter a little differently from the PS4's (the long
// assembly name, negative ids for boxed value types), so its output is turned into the PS4's (Ps4Format), and the
// tool first proves that on the save itself: the save re-written must equal it byte for byte and its hash must come
// out as stored. Only then are SaveQuest's own debug_all_chr_enable / debug_all_bht_chr_enable called and the save
// written with the new hash. Runs on the PC with Mono, on the player's own save and game files.
//   mono SdsUnlock.exe <Media/Managed folder> <save in> <save out>
using System;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.Serialization.Formatters.Binary;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

static class SdsUnlock {
    const BindingFlags Any = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static | BindingFlags.Instance;
    static readonly Encoding Latin1 = Encoding.GetEncoding(28591);

    static byte[] Ps4Format(byte[] b) {
        const string full = "Assembly-CSharp, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null";
        string s = Latin1.GetString(b).Replace((char)full.Length + full, (char)15 + "Assembly-CSharp");
        var o = Latin1.GetBytes(s);
        var re = new Regex(@"\x05([\x00-\xff]{4})([\x01-\x40])([A-Za-z_][A-Za-z0-9_+\[\]`.]*)", RegexOptions.CultureInvariant);
        foreach (Match m in re.Matches(Latin1.GetString(o))) {
            int id = BitConverter.ToInt32(o, m.Groups[1].Index);
            if (id < 0 && m.Groups[3].Length >= m.Groups[2].Value[0]) {
                BitConverter.GetBytes(-id).CopyTo(o, m.Groups[1].Index);
            }
        }
        return o;
    }

    static byte[] Serialize(object o) {
        var ms = new MemoryStream();
        new BinaryFormatter().Serialize(ms, o);
        return Ps4Format(ms.ToArray());
    }

    static byte[] Buffer(byte[] b) { // MemoryStream.GetBuffer(): the capacity, 256 doubled until it fits
        int cap = 256;
        while (cap < b.Length) cap *= 2;
        var buf = new byte[cap];
        b.CopyTo(buf, 0);
        return buf;
    }

    static byte[] Hash(object savedata) => MD5.Create().ComputeHash(Buffer(Serialize(savedata)));

    static string Count(object quest, string field) {
        var list = (Array)quest.GetType().GetField(field, Any).GetValue(quest);
        int on = 0;
        foreach (var c in list) {
            if (c != null && Convert.ToInt64(c.GetType().GetField("m_enable", Any).GetValue(c)) != 0) on++;
        }
        return on + " of " + list.Length;
    }

    static int Main(string[] args) {
        if (args.Length != 3) {
            Console.Error.WriteLine("mono SdsUnlock.exe <Media/Managed> <save in> <save out>");
            return 2;
        }
        string managed = Path.GetFullPath(args[0]);
        AppDomain.CurrentDomain.AssemblyResolve += (s, e) => {
            string p = Path.Combine(managed, new AssemblyName(e.Name).Name + ".dll");
            return File.Exists(p) ? Assembly.LoadFrom(p) : null;
        };
        var asm = Assembly.LoadFrom(Path.Combine(managed, "Assembly-CSharp.dll"));
        var fileType = asm.GetType("SaveFile");
        var orig = File.ReadAllBytes(args[1]);
        var read = new MemoryStream(orig);
        var save = new BinaryFormatter().Deserialize(read);
        var stored = (byte[])fileType.GetField("md5_hash", Any).GetValue(save);
        var data = fileType.GetField("savedata", Any).GetValue(save);

        // The proof on the save itself.
        var again = Serialize(save);
        if (!again.SequenceEqual(orig.Take((int)read.Position))) {
            Console.Error.WriteLine("STOP: this save cannot be written back exactly (another game version?); nothing changed");
            return 1;
        }
        if (!Hash(data).SequenceEqual(stored)) {
            Console.Error.WriteLine("STOP: the save's own hash does not come out as stored; nothing changed");
            return 1;
        }
        Console.WriteLine("save checked: written back byte for byte, hash " + BitConverter.ToString(stored).Replace("-", "").ToLower());

        var quest = data.GetType().GetField("m_quest", Any).GetValue(data);
        Console.WriteLine("before: characters " + Count(quest, "m_chr") + ", Boarhat characters " + Count(quest, "m_bht_chr"));
        quest.GetType().GetMethod("debug_all_chr_enable", Any).Invoke(quest, null);
        quest.GetType().GetMethod("debug_all_bht_chr_enable", Any).Invoke(quest, null);
        Console.WriteLine("after:  characters " + Count(quest, "m_chr") + ", Boarhat characters " + Count(quest, "m_bht_chr"));

        fileType.GetField("md5_hash", Any).SetValue(save, Hash(data));
        var output = Buffer(Serialize(save));
        // Read back as the game does: its hash must match its savedata.
        var check = new BinaryFormatter().Deserialize(new MemoryStream(output));
        if (!Hash(fileType.GetField("savedata", Any).GetValue(check)).SequenceEqual((byte[])fileType.GetField("md5_hash", Any).GetValue(check))) {
            Console.Error.WriteLine("STOP: the new save does not pass the game's check; nothing written");
            return 1;
        }
        File.WriteAllBytes(args[2], output);
        Console.WriteLine("written: " + args[2] + " (" + output.Length + " bytes)");
        return 0;
    }
}
