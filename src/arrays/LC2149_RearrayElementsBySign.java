// Difficulty: Medium

package arrays;

public class LC2149_RearrayElementsBySign {
    class Solution {
        public int[] rearrangeArray(int[] nums) {
            int pos = 0, neg  = 1;
            int[] result = new int[nums.length];
            for(int i=0; i<nums.length; i++){
                if(nums[i]>=0 && pos<result.length){
                    result[pos] = nums[i];
                    pos=pos+2;
                }
                else if(nums[i]<0 && neg<result.length){
                    result[neg] = nums[i];
                    neg=neg+2;
                }
            }
            return result;
        }
    }
    void main(){
        Solution obj = new Solution();
        int[] ans = obj.rearrangeArray(new int[]{3,1,-2,-5,2,-4});
        for(int val: ans) System.out.println(val);
    }
}
