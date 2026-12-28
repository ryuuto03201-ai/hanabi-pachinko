using UdonSharp;
using VRC.SDKBase;

/// <summary>同じオブジェクトの VRCStation に座る。</summary>
[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class ChillSeat : UdonSharpBehaviour
{
    public override void Interact()
    {
        Networking.LocalPlayer.UseAttachedStation();
    }
}
